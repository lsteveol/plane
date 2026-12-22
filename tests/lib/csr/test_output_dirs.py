import pytest

from plane import IO, Bool, Input, Module, Output, emitVerilog
from plane.lib.csr import Register, RegisterBlock, RWField


class _Wire(Module):
    def elaborate(self):
        self.a = IO(Input(Bool()), name="a")
        self.y = IO(Output(Bool()), name="y")
        self.y @= self.a


def _block():
    return RegisterBlock(name="t", registers=[Register(name="r", offset=0, fields=[RWField(name="f", width=1)])])


@pytest.mark.parametrize(
    "write",
    [
        lambda path: _block().to_uvm_ral(path),
        lambda path: _block().to_c_header(path),
        lambda path: _block().to_yaml(path),
        lambda path: emitVerilog(_Wire(), filename=str(path)),
    ],
    ids=["ral", "c_header", "yaml", "verilog"],
)
def test_missing_directories_are_created(tmp_path, write):
    path = tmp_path / "a" / "b" / "out"
    write(path)
    assert path.is_file()
