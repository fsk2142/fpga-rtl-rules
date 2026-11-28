`timescale 1ns/1ps
module rtl_template_tb;
    reg clk = 0;
    always #5 clk = ~clk;
    reg rst_n = 0;
    reg en = 0;
    reg [31:0] input_data = 0;
    wire [31:0] output_data;
    reg start = 0, complete = 0;
    wire busy, done;
    reg s_valid = 0, m_ready = 0;
    reg [7:0] s_data = 0;
    reg s_last = 0;
    wire s_ready, m_valid, m_last;
    wire [7:0] m_data;

    rtl_register_template reg_dut (.i_clk(clk), .i_rst_n(rst_n), .i_en(en), .i_data(input_data), .o_data(output_data));
    rtl_fsm_template fsm_dut (.i_clk(clk), .i_rst_n(rst_n), .i_start(start), .i_complete(complete), .o_busy(busy), .o_done(done));
    rtl_axis_datapath_template #(.DATA_W(8)) axis_dut (.i_clk(clk), .i_rst_n(rst_n),
        .s_axis_tvalid(s_valid), .s_axis_tready(s_ready), .s_axis_tdata(s_data), .s_axis_tlast(s_last),
        .m_axis_tvalid(m_valid), .m_axis_tready(m_ready), .m_axis_tdata(m_data), .m_axis_tlast(m_last));

    task tick;
        @(posedge clk);
        #1;
    endtask

    reg [7:0] queue_data [0:1023];
    reg queue_last [0:1023];
    integer wr = 0, rd = 0, sent = 0, received = 0, cycle = 0;
    integer burst_sent, burst_received;
    reg stalled = 0;
    reg [7:0] held_data;
    reg held_last;
    reg pending = 0;

    task sample_stream;
        @(posedge clk);
        if (!rst_n) begin
            wr = 0;
            rd = 0;
            stalled = 0;
        end else begin
            if (stalled && (!m_valid || m_data !== held_data || m_last !== held_last))
                $fatal(1, "Payload or valid changed while stalled");
            if (s_valid && s_ready) begin
                queue_data[wr] = s_data;
                queue_last[wr] = s_last;
                wr = wr + 1;
                sent = sent + 1;
            end
            if (m_valid && m_ready) begin
                if (rd >= wr || m_data !== queue_data[rd] || m_last !== queue_last[rd])
                    $fatal(1, "Stream loss, reorder, duplication or last mismatch");
                rd = rd + 1;
                received = received + 1;
            end
            stalled = m_valid && !m_ready;
            held_data = m_data;
            held_last = m_last;
        end
        pending = rst_n && s_valid && !s_ready;
        #1;
        if (!rst_n && m_valid !== 1'b0) $fatal(1, "Reset did not flush valid");
    endtask

    initial begin
        tick();
        if (output_data !== 0 || busy !== 0 || done !== 0) $fatal(1, "Reset failed");
        @(negedge clk);
        rst_n = 1;
        en = 1;
        input_data = 32'h12345678;
        start = 1;
        tick();
        if (output_data !== input_data || !busy || done) $fatal(1, "Sample/start failed");
        @(negedge clk);
        en = 0;
        input_data = 32'h87654321;
        start = 0;
        tick();
        if (output_data !== 32'h12345678 || !busy || done) $fatal(1, "Hold failed");
        @(negedge clk);
        complete = 1;
        tick();
        if (busy || !done) $fatal(1, "Completion failed");
        @(negedge clk);
        complete = 0;
        start = 1;
        tick();
        if (busy || done) $fatal(1, "Done must return to idle and ignore start");
        @(negedge clk);
        start = 0;
        force fsm_dut.state = 2'b11;
        #1;
        if (busy || done) $fatal(1, "Unused encoding output failed");
        release fsm_dut.state;
        tick();
        if (fsm_dut.state !== 2'b00 || busy || done) $fatal(1, "RTL default recovery failed");

        for (cycle = 0; cycle < 180; cycle = cycle + 1) begin
            @(negedge clk);
            rst_n = !(cycle == 70 || cycle == 71);
            m_ready = (cycle % 7 >= 2);
            if (!rst_n) begin
                s_valid = 0;
                pending = 0;
            end else if (!pending) begin
                s_valid = (cycle % 4 != 0);
                s_data = sent;
                s_last = (sent % 5 == 4);
            end
            sample_stream();
        end
        @(negedge clk);
        s_valid = 0;
        m_ready = 1;
        repeat (4) sample_stream();
        if (rd != wr) $fatal(1, "Drain failed");
        burst_sent = sent;
        burst_received = received;
        for (cycle = 0; cycle < 20; cycle = cycle + 1) begin
            @(negedge clk);
            s_valid = 1;
            s_data = sent;
            s_last = (cycle % 4 == 3);
            sample_stream();
        end
        @(negedge clk);
        s_valid = 0;
        sample_stream();
        if (sent - burst_sent != 20 || received - burst_received != 20 || rd != wr)
            $fatal(1, "One beat per cycle throughput failed");
        @(negedge clk);
        rst_n = 0;
        en = 1;
        tick();
        if (output_data !== 0) $fatal(1, "Reset must take priority over enable");
        $display("TEMPLATES_PASS: register, AXIS scoreboard/stalls/reset/throughput, FSM RTL transitions/default");
        $finish;
    end
    initial begin
        #100000;
        $fatal(1, "Bounded test timed out");
    end
endmodule
