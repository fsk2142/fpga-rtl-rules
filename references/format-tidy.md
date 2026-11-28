# 使用随包提供的 format_tidy

RTL 编写以本 skill 的规则为依据。`tools/format_tidy/` 包含可选的完整检查器和九条机械整理规则，使用 Python 3.10 或更新版本，无需第三方库。若任务只需自检文件卫生，按[轻量检查说明](mechanical-checks.md)执行。

## 选择能力

| 任务 | 选择与边界 |
| --- | --- |
| 普通编码、BOM、换行与空白 | 优先使用包内只读轻量脚本；仍保留词法保护与未判定项 |
| 行宽、文件头、章节、首尾指令、固定列位等 | 使用随包检查器选择规则，核对报告与覆盖范围 |
| 用户要求实际整理格式 | 先看对应修改器支持范围、预演结果和源哈希，再在已授权范围应用；不能据“机械”二字改接口或逻辑 |
| 端口绑定、宏展开、CDC、功能与时序 | 保留待确认和独立验证，不能当成纯格式脚本的保证 |

报告的规则元数据列明覆盖范围。V15、V1、N1、N3、N5、N6、V2、R04 等规则为部分覆盖，涉及字面量、头文件、包、多单元或条件作用区时按诊断保留待复核项。

## 调用前

传入工程根目录、待处理的 RTL 文件和报告路径。若工程存在 `format_tidy/design_modules.json`，使用该工程的模块登记、端口前缀和条件编译信息。登记的关联模块只供读取端口定义，检查与整理仍以指定文件及 RTL 范围、FSK 作者门槛为准。便携目录可从任意工作目录调用。以下示例从 skill 根目录运行，在其他工作目录中用工具的绝对路径。

```text
python -X utf8 -B "tools/format_tidy/fpga_rtl_format_check/fpga_rtl_format_check_all.py" --root "<project>" --rule R03 --rule V16 --output "<report.json>" "<rtl-file>"
python -X utf8 -B "tools/format_tidy/fpga_rtl_format_cleanup/fpga_rtl_format_cleanup.py" --dry-run --root "<project>" --report "<report.json>" --rule V16 "<rtl-file>"
```

检查后核对报告所列已查、跳过、待确认和需人工复核的项目，并记录实际运行的规则。省略 `--rule` 可运行全部已注册检查器，仍按各自覆盖范围判断。

## 修改器

支持 R02、R06、R59、R61、R63、V5、V15、V16、V25，默认只预演并复核候选改动。任务包含实际整理时，确认报告与当前源哈希匹配，再将 `--dry-run` 换为 `--apply`。应用后核对差异、重查相关规则并验证再次预演无改动。保留整理器未处理的诊断供人工复核。
