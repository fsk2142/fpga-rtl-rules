    task automatic exercise_domain_@@INDEX@@();
        // A nonzero enabled sample during reset checks reset priority.
        @@I_RST_N@@ = 0;
        @@I_EN@@ = 1;
        @@I_DATA@@ = '1;
        @(posedge @@I_CLK@@);
        #1fs;
        if (@@O_DATA@@ !== '0) $fatal(1, "Domain @@INDEX@@ reset failed");
`ifdef FSK_FPGA_SCAFFOLD_COVERAGE
        cov_@@INDEX@@.sample(0);
`endif

        @(negedge @@I_CLK@@);
        @@I_RST_N@@ = 1;
        @(posedge @@I_CLK@@);
        #1fs;
        if (@@O_DATA@@ !== '1) $fatal(1, "Domain @@INDEX@@ capture failed");
`ifdef FSK_FPGA_SCAFFOLD_COVERAGE
        cov_@@INDEX@@.sample(1);
`endif

        @(negedge @@I_CLK@@);
        @@I_EN@@ = 0;
        @@I_DATA@@ = '0;
        @(posedge @@I_CLK@@);
        #1fs;
        if (@@O_DATA@@ !== '1) $fatal(1, "Domain @@INDEX@@ hold failed");
`ifdef FSK_FPGA_SCAFFOLD_COVERAGE
        cov_@@INDEX@@.sample(2);
`endif
    endtask
