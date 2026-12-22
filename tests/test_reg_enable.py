from tests.conftest import compile_verilog
from plane import *


class TestRegEnable:
    def test_enable_with_async_reset(self):
        class M(Module):
            def elaborate(self):
                self.clk = IO(Input(Clock()), name="clk")
                self.rst = IO(Input(AsyncLowReset()), name="rst")
                self.en = IO(Input(Bool()), name="en")
                self.in1 = IO(Input(Bits(8)), name="in1")
                self.out1 = IO(Output(Bits(8)), name="out1")
                self.out2 = IO(Output(Bits(8)), name="out2")
                self.r1 = Reg(Bits(8), init=3, name="r1")
                self.r1.set_enable(self.en)
                self.r1 @= self.in1
                self.r2 = Reg(Bits(8), init=0, name="r2")
                self.r2 @= self.in1
                self.out1 @= self.r1
                self.out2 @= self.r2

        expected = """module M (
  input  logic       clk,
  input  logic       rst,
  input  logic       en,
  input  logic [7:0] in1,
  output logic [7:0] out1,
  output logic [7:0] out2
);

  always_ff @(posedge clk or negedge rst) begin
    if (!rst) begin
      out1 <= 8'd3; // optimized from r1
      out2 <= 8'd0; // optimized from r2
    end else begin
      if (en) begin
        out1 <= in1; // optimized from r1
      end
      out2 <= in1; // optimized from r2
    end
  end

endmodule"""
        sv = emitVerilog(M())
        assert sv == expected
        compile_verilog(sv)

    def test_enable_without_reset(self):
        class M(Module):
            def elaborate(self):
                self.clk = IO(Input(Clock()), name="clk")
                self.en = IO(Input(Bool()), name="en")
                self.in1 = IO(Input(Bits(8)), name="in1")
                self.out1 = IO(Output(Bits(8)), name="out1")
                self.r1 = Reg(Bits(8), name="r1")
                self.r1.set_enable(self.en)
                self.r1 @= self.in1
                self.out1 @= self.r1

        expected = """module M (
  input  logic       clk,
  input  logic       en,
  input  logic [7:0] in1,
  output logic [7:0] out1
);

  always_ff @(posedge clk) begin
    if (en) begin
      out1 <= in1; // optimized from r1
    end
  end

endmodule"""
        sv = emitVerilog(M())
        assert sv == expected
        compile_verilog(sv)
