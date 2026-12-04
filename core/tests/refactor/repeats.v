// The counter of the ticks of the machine.
module counter(input clk, output reg [7:0] count);
  // Reset the counter when the machine stops.
  always @(posedge clk) begin
    count <= {count[6:0], 1'b0};
  end
  // Reset the counter when the machine stops.
  initial count = 0;
endmodule
