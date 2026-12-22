import pytest

from plane import AsyncLowReset, Bool, Clock, IO, Input, Module, UInt, emitVerilog
from plane.lib.csr import Register, RegisterBlock, RWField, WOField


@pytest.mark.parametrize("field_cls", [RWField, WOField])
def test_plain_write_field_uses_enable_not_feedback_mux(field_cls):
    class Top(Module):
        def elaborate(self):
            self.clk = IO(Input(Clock()), name="clk")
            self.rst = IO(Input(AsyncLowReset()), name="rst")
            self.addr = IO(Input(UInt(8)), name="addr")
            self.we = IO(Input(Bool()), name="we")
            self.re = IO(Input(Bool()), name="re")
            self.wdata = IO(Input(UInt(32)), name="wdata")
            self.be = IO(Input(UInt(4)), name="be")

            block = RegisterBlock(
                name="enable_flops",
                registers=[
                    Register(
                        name="ctrl",
                        offset=0,
                        fields=[field_cls(name="val", width=8, offset=0, reset=0)],
                    ),
                ],
            )
            self.csr = block.build()
            self.csr.io_clk @= self.clk
            self.csr.io_rst @= self.rst
            self.csr.io_addr @= self.addr
            self.csr.io_write_en @= self.we
            self.csr.io_read_en @= self.re
            self.csr.io_write_data @= self.wdata
            self.csr.io_byte_en @= self.be

    sv = emitVerilog(Top())
    assert "if (ctrl_we) begin" in sv
    assert "val_next" not in sv
    assert "~byte_en_mask[7:0]" in sv
