    bit test_passed = 0;
    bit @@I_CLK@@ = 0;
    logic i_rst_n = 0;
    logic i_start = 0;
    logic i_complete = 0;
    wire o_busy;
    wire o_done;

    always #(@@TB_PERIOD@@ / 2.0) @@I_CLK@@ = ~@@I_CLK@@;

    @@MODULE@@ dut (
        .@@I_CLK@@(@@I_CLK@@),
        .i_rst_n(i_rst_n),
        .i_start(i_start),
        .i_complete(i_complete),
        .o_busy(o_busy),
        .o_done(o_done)
    );

    typedef enum { RESET, START, BUSY, COMPLETE, RETURN_IDLE } scenario_t;

`ifdef FSK_FPGA_SCAFFOLD_COVERAGE
    covergroup fsm_coverage with function sample(scenario_t scenario);
        option.per_instance = 1;
        case_cp: coverpoint scenario {
            bins reset_case = {RESET};
            bins start_case = {START};
            bins busy_case = {BUSY};
            bins complete_case = {COMPLETE};
            bins return_case = {RETURN_IDLE};
        }
    endgroup
    fsm_coverage coverage_data = new;
`endif

    task automatic check_state(input bit busy, done, input scenario_t scenario);
        @(posedge @@I_CLK@@);
        #1fs;
        if ({o_busy, o_done} !== {busy, done})
            $fatal(1, "FSM case %s: expected busy=%b done=%b, got busy=%b done=%b",
                   scenario.name(), busy, done, o_busy, o_done);
`ifdef FSK_FPGA_SCAFFOLD_COVERAGE
        coverage_data.sample(scenario);
`endif
    endtask

    task automatic drive(input bit reset_n, start, complete);
        @(negedge @@I_CLK@@);
        i_rst_n = reset_n;
        i_start = start;
        i_complete = complete;
    endtask

    initial begin
        check_state(0, 0, RESET);
        drive(1, 1, 1); // IDLE accepts start and ignores complete.
        check_state(1, 0, START);
        drive(1, 1, 0); // RUN ignores more start requests.
        check_state(1, 0, BUSY);
        drive(1, 0, 1);
        check_state(0, 1, COMPLETE);
        drive(1, 1, 0); // DONE ignores start while returning to IDLE.
        check_state(0, 0, RETURN_IDLE);
        drive(1, 1, 0);
        check_state(1, 0, START);
        drive(0, 1, 1); // Reset overrides a pending completion in RUN.
        check_state(0, 0, RESET);
`ifdef FSK_FPGA_SCAFFOLD_COVERAGE
        if (coverage_data.get_inst_coverage() != 100.0)
            $fatal(1, "FSM smoke bins incomplete");
`endif
        test_passed = 1;
        $display("Scaffold FSM transition and reset cases completed");
        $finish;
    end

    initial begin
        #@@TB_TIMEOUT@@;
        $fatal(1, "Scaffold testbench timed out");
    end
