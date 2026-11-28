# -*- coding: utf-8 -*-
"""用途：检查 R64 标识符分段是否处处使用登记词形，输出可定位的源码诊断。

**这条规则是从本轮实际踩到的坑里长出来的，不是从风格书上抄的**：

1. `eth_mdio_master.sv:40` 的 `i_phyad` / `i_regad`。两个词根粘成了一个词，
   而项目里 `addr` 用了 269 次、`ad` 单独出现的次数是 0 —— `ad` 是被粘住的碎片，
   不是项目采纳的缩写。
2. `eth_tcp_tx.sv:267` 的 `ck_lanemask`。`lane` 与 `mask` 都是项目在用的词，
   `lanemask` 把两个词连写了。
3. 同一文件里 `phyad`（扫描游标）与 `phy_addr`（命中地址）**并存**，
   而父层 `eth_hw_core.sv` 已经把同一个东西叫 `PHY_ADDR_LO`。
   这不是「新造缩写」，是同一概念在一处漏了下划线。

**为什么 R37 抓不到这些**：R37 只查白名单里的旧缩写（`lk`、`br`），而且要求
「新旧名字在同一文件里并存」才报告。`i_phyad` 的对应全称 `i_phy_addr` 当时并不存在，
于是它一个字都不报。R64 判的是**词形本身**，与是否有对照物无关。

**与 R37 的分工**：R37 管「某个缩写是不是被授权的旧写法」；R64 管
「两个词之间该不该有下划线」。同一条诊断可能被两条规则各命中一次，
按 `2.2` 关联，不重复计数。

判定方法：把标识符按下划线切成段，对每段尝试所有二分位置，
若两半都在登记词表里、且**两半各自长度 >= 3**，则整段是两个词被粘在一起。
`ad` 作为 `addr` 的固定短形单独放行（否则 `phyad` 切不出来）。

**刻意不报的**：
* 全大写标识符（参数/宏按 R40 本就是另一套外形，`PHYAD_LO` 由 6.4 家族词表裁决）
* 协议原生词（`tdata`/`tvalid`/`tuser`、`aresetn` 等，按 AMBA/IEEE 规范保留）
* 测试台的命名空间前缀（`toptop_`、`iptop_`、`sec_mdio_` 等）——
  那是「这段测试的名字」，与后面的 `u_dut` 粘着是设计意图
* 覆盖点 bin 名（`bins phyad = {[36:40]}`）—— 那是 IEEE 802.3 Clause 22 的帧相位标签

**这条规则的教训（写进来是为了后人别重犯）**：第一版按「两半都在词根表」判，
把 `idle`（id+le）、`load`（lo+ad）、`best`（be+st）、`valid`（val+id）
全报了 —— 因为词表里有 `id`/`lo`/`be`/`val`。加了「各 >= 3 字符」这一条才收敛。
第二版按「是某个完整词的前缀」判，又把 `by`（bytes）、`he`（heal）、`fi`（fifo）
全报了 —— 同前缀不等于同一词。所以判据必须是**两边都是完整的词**，
不是「能切开」，也不是「像某个词的截断」。
"""

import re

from fpga_rtl_format_common import Finding, run


RULE_ID = "R64"
TITLE = "标识符分段使用登记词形"
CATEGORY = "naming"
COVERAGE = "partial"

# 项目登记词表：每个词都以独立下划线分段的形式在库里高频出现过。
# 不在这张表里的词一律不当成「半个粘着词」，宁可漏报也不误报 ——
# 误报会让整条规则被忽略，那比漏报更糟。
WORDS = frozenset("""
addr ad phy reg len data dat cnt err cfg req ack sync meta src dst clk rst
mac udp tcp icmp arp mdio mdc axis rgmii gmii crc fcs ifg buf que ptr mask
stat num idx size top slot prof page ext ver frame hdr pay seq nxt cur pkt
seg win rto mss tot min max ctl cyc dly val vld rdy wr rd tmo div sel bus
cks cksum lane beat tap phase step idle scan guard per req rep hit miss drop
""".split())

# 协议原生词：整段命中即豁免（AMBA AXI/AXIS、Xilinx 原语端口名）。
#
# **`phyad` / `regad` 不在这张表里，这是故意的。** IEEE 802.3 Clause 22 的帧字段名是
# 全大写的 `PHYAD` / `REGAD`，它们在注释与 covergroup bin 里保留；而小写的
# `i_phyad` / `phyad` 是**项目信号**，正是本规则要抓的对象。
# 第一版把它们放进这张表，结果 `i_phyad` 被当成协议词豁免掉了 ——
# 豁免表一旦放错东西，规则就只对了一半的对象生效。
PROTOCOL = frozenset("""
tdata tkeep tvalid tready tlast tuser awaddr awprot awvalid awready wdata
wstrb wvalid wready bresp bvalid bready araddr arprot arvalid arready rdata
rresp rvalid rready aresetn aclk divclk iodelay odelay idelay
""".split())

# 测试台命名空间前缀：剥掉之后再判（不改名，也不报告）
NS_PREFIX = re.compile(
    r"^(?:toptop|iptop|utop|mtop|ftx|frx|phrx|sec_toptop|sec_iptop|sec_statrd|"
    r"statrd|idlenokill|mdiophym|mdio_fr|calentry|cov_cg|cg|cov|sec|m2|m3|"
    r"p2_|dut|exp|rel|model|master|mst)_", re.I)

IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
DECLARATION = re.compile(
    r"^[ \t]*(?:(\*[^\r\n]*?\*)[ \t]*)?"
    # 端口必须算在内：`input wire [4:0] i_phyad` 的 `input` 在 `wire` 前面，
    # 只认 `wire|logic|...` 会漏掉全部端口 —— 第一版就是这么漏掉 i_phyad 的。
    r"(input|output|inout|wire|logic|reg|bit|parameter|localparam)\s+"
    r"(?:(?:signed|unsigned|int|integer|logic|wire|reg|bit)\s+)*"
    r"(?:\[[^\]\r\n]+\][ \t]*)?(?P<name>[A-Za-z_]\w*)",
    re.M)
BIN_DECL = re.compile(r"(?:ignore_bins|illegal_bins|wildcard\s+bins|bins)\s+(?P<name>[A-Za-z_]\w*)")


def split_point(segment):
    """返回第一个「两半都是 ≥3 字符登记词」的切分点，没有则 None。

    `ad` 例外：它是 addr 的固定短形，允许短于 3 字符，但另一半必须 ≥3。
    """
    for i in range(2, len(segment) - 1):
        a, b = segment[:i], segment[i:]
        if a not in WORDS or b not in WORDS:
            continue
        if a == "ad" or b == "ad":
            other = b if a == "ad" else a
            if len(other) >= 3:
                return a, b
            continue
        if len(a) >= 3 and len(b) >= 3:
            return a, b
    return None


def check(source):
    """逐条报告粘连的分段。"""
    bins = {m.group("name") for m in BIN_DECL.finditer(source.code)}

    for declaration in DECLARATION.finditer(source.code):
        name = declaration["name"]
        if name in bins or name.isupper() or name.upper() == name:
            continue
        core = NS_PREFIX.sub("", name.lower())
        parts = [p for p in core.split("_") if p]
        for segment in parts:
            if len(segment) < 4 or segment in PROTOCOL:
                continue
            hit = split_point(segment)
            if hit:
                a, b = hit
                fixed = "%s_addr" % a if b == "ad" else "ad_%s" % b if a == "ad" \
                    else "%s_%s" % (a, b)
                yield Finding(
                    *declaration.span("name"),
                    "%s 的分段 %s 是两个登记词粘在一起，应写作 %s。"
                    % (name, segment, fixed),
                    "warning", "serious")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
