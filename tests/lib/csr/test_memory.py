import pytest

from plane.lib.csr import Memory, Register, RegisterBlock, RegisterSystem, RWField


def _block(width=32):
    return RegisterBlock(
        name="ctrl_regs",
        width=width,
        registers=[Register(name="ctrl", offset=0, fields=[RWField(name="en", width=1)])],
    )


def _system(width=32):
    return RegisterSystem(
        name="ucss",
        children=[
            _block(width).to_system_child(file="ctrl.yaml", name="ctrl", offset=0, address_space=0x100),
            Memory(name="imem", depth=1024).to_system_child(offset=0x10000),
            Memory(name="rom", depth=16, access="RO").to_system_child(offset=0x20000),
        ],
    )


def test_address_space_follows_depth():
    assert _system().children[1].address_space == 0x1000


def test_yaml_round_trip(tmp_path):
    system = _system()
    system.children[0].obj.to_yaml(tmp_path / "ctrl.yaml")
    system.to_yaml(tmp_path / "ucss.yaml")
    loaded = RegisterSystem.from_yaml(tmp_path / "ucss.yaml")
    assert loaded.to_yaml() == system.to_yaml()


@pytest.mark.parametrize(
    "kwargs, message",
    [
        ({"depth": 0}, "depth"),
        ({"depth": 4, "width": 64}, "width"),
        ({"depth": 4, "access": "WO"}, "access"),
    ],
)
def test_bad_memory(kwargs, message):
    with pytest.raises(ValueError, match=message):
        Memory(name="m", **kwargs)._validate()


@pytest.mark.parametrize(
    "offset, address_space, message",
    [(0x80, None, "overlaps"), (0x10002, None, "word aligned"), (0x10000, 0x10, "inherent")],
)
def test_bad_placement(offset, address_space, message):
    system = _system()
    system.children = [system.children[0], Memory(name="m", depth=64).to_system_child(offset, address_space)]
    with pytest.raises(ValueError, match=message):
        system._validate()


def test_wide_block_rejected():
    with pytest.raises(ValueError, match="wider than 32"):
        _system(width=64)._validate()


def test_uvm_ral():
    ral = _system().to_uvm_ral()
    assert "class ucss_imem extends uvm_mem;" in ral
    assert 'super.new(name, 1024, 32, "RW", UVM_NO_COVERAGE);' in ral
    assert "default_map.add_mem(imem, 'h10000, \"RW\");" in ral
    assert "default_map.add_mem(rom, 'h20000, \"RO\");" in ral


def test_c_header(tmp_path):
    _system().to_c_header(tmp_path)
    header = (tmp_path / "ucss.h").read_text()
    assert "#define UCSS_IMEM_OFFSET    0x10000" in header
    assert "#define UCSS_IMEM_SIZE     0x1000" in header
    assert '#include "imem.h"' not in header


def test_html(tmp_path):
    _system().to_html(tmp_path)
    page = (tmp_path / "systems" / "ucss.html").read_text()
    assert "memory (1024 x 32, RW)" in page
    assert "ucss.imem" in (tmp_path / "_static" / "search.json").read_text()
