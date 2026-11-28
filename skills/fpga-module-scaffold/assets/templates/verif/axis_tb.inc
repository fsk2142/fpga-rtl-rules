    localparam int DATA_W = 8;
    bit test_passed = 0;
    bit @@I_CLK@@ = 0;
    logic i_rst_n = 0;
    logic s_axis_tvalid = 1;
    wire s_axis_tready;
    logic [DATA_W-1:0] s_axis_tdata = '0;
    logic s_axis_tlast = 0;
    wire m_axis_tvalid;
    logic m_axis_tready = 1;
    wire [DATA_W-1:0] m_axis_tdata;
    wire m_axis_tlast;

    always #(@@TB_PERIOD@@ / 2.0) @@I_CLK@@ = ~@@I_CLK@@;

    @@MODULE@@ #(.DATA_W(DATA_W)) dut (
        .@@I_CLK@@(@@I_CLK@@),
        .i_rst_n(i_rst_n),
        .s_axis_tvalid(s_axis_tvalid),
        .s_axis_tready(s_axis_tready),
        .s_axis_tdata(s_axis_tdata),
        .s_axis_tlast(s_axis_tlast),
        .m_axis_tvalid(m_axis_tvalid),
        .m_axis_tready(m_axis_tready),
        .m_axis_tdata(m_axis_tdata),
        .m_axis_tlast(m_axis_tlast)
    );

    typedef enum { RESET, ACCEPT, STALLED, REPLACE, DRAIN, EMPTY, RESET_OCCUPIED } scenario_t;

`ifdef FSK_FPGA_SCAFFOLD_COVERAGE
    covergroup axis_coverage with function sample(scenario_t scenario);
        option.per_instance = 1;
        case_cp: coverpoint scenario {
            bins reset_case = {RESET};
            bins accept_case = {ACCEPT};
            bins stalled_case = {STALLED};
            bins replace_case = {REPLACE};
            bins drain_case = {DRAIN};
            bins empty_case = {EMPTY};
            bins reset_occupied_case = {RESET_OCCUPIED};
        }
    endgroup
    axis_coverage coverage_data = new;
`endif

    task automatic check_edge(input bit ready, valid, input bit [DATA_W-1:0] data,
                              input bit last, input scenario_t scenario);
        @(posedge @@I_CLK@@);
        if ({s_axis_tready, m_axis_tvalid} !== {ready, valid})
            $fatal(1, "AXIS case %s: expected ready=%b valid=%b, got ready=%b valid=%b",
                   scenario.name(), ready, valid, s_axis_tready, m_axis_tvalid);
        if (valid && {m_axis_tdata, m_axis_tlast} !== {data, last})
            $fatal(1, "AXIS case %s: expected data=%h last=%b, got data=%h last=%b",
                   scenario.name(), data, last, m_axis_tdata, m_axis_tlast);
`ifdef FSK_FPGA_SCAFFOLD_COVERAGE
        if (scenario != RESET_OCCUPIED)
            coverage_data.sample(scenario);
`endif
    endtask

    task automatic drive(input bit reset_n, valid, input bit [DATA_W-1:0] data,
                         input bit last, ready);
        @(negedge @@I_CLK@@);
        i_rst_n = reset_n;
        s_axis_tvalid = valid;
        s_axis_tdata = data;
        s_axis_tlast = last;
        m_axis_tready = ready;
    endtask

    initial begin
        @(posedge @@I_CLK@@);
        #1fs;
        if ({s_axis_tready, m_axis_tvalid} !== 2'b00)
            $fatal(1, "AXIS reset must block input and clear valid");
`ifdef FSK_FPGA_SCAFFOLD_COVERAGE
        coverage_data.sample(RESET);
`endif
        drive(1, 1, 8'h12, 1, 0);
        check_edge(1, 0, '0, 0, ACCEPT);
        drive(1, 1, 8'h34, 0, 0);
        repeat (2) check_edge(0, 1, 8'h12, 1, STALLED);
        drive(1, 1, 8'h34, 0, 1);
        check_edge(1, 1, 8'h12, 1, REPLACE);
        drive(1, 1, 8'h56, 1, 1);
        check_edge(1, 1, 8'h34, 0, REPLACE);
        drive(1, 0, '0, 0, 1);
        check_edge(1, 1, 8'h56, 1, DRAIN);
        check_edge(1, 0, '0, 0, EMPTY);

        drive(1, 1, 8'h78, 1, 0);
        check_edge(1, 0, '0, 0, ACCEPT);
        drive(0, 1, 8'hab, 0, 0);
        check_edge(0, 1, 8'h78, 1, RESET_OCCUPIED);
        #1fs;
        if (m_axis_tvalid !== 1'b0)
            $fatal(1, "AXIS reset must discard a pending output");
        drive(1, 0, '0, 0, 1);
        check_edge(1, 0, '0, 0, EMPTY);
`ifdef FSK_FPGA_SCAFFOLD_COVERAGE
        coverage_data.sample(RESET_OCCUPIED);
        if (coverage_data.get_inst_coverage() != 100.0)
            $fatal(1, "AXIS smoke bins incomplete");
`endif
        test_passed = 1;
        $display("Scaffold AXIS transfer, stall, drain and reset cases completed");
        $finish;
    end

    initial begin
        #@@TB_TIMEOUT@@;
        $fatal(1, "Scaffold testbench timed out");
    end
