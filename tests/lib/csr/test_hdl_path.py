from plane.lib.csr import RCField, Register, RegisterBlock, RegisterSystem, RWField


def _block(**kwargs):
    return RegisterBlock(
        name="irq",
        registers=[
            Register(
                name="r",
                offset=0,
                fields=[RWField(name="en", width=1, offset=0), RCField(name="evt", width=1, offset=1)],
            )
        ],
        **kwargs,
    )


def _system(**kwargs):
    block = _block()
    block_child = block.to_system_child(file="irq.yaml", name="irq0", offset=0, address_space=0x100, **kwargs)
    return RegisterSystem(name="soc", children=[block_child])


def test_slices_follow_rtl_names():
    ral = _block().to_uvm_ral()
    assert 'r.add_hdl_path_slice("r_en", 0, 1);' in ral
    assert 'r.add_hdl_path_slice("r_evt_reg", 1, 1);' in ral


def test_bare_field_ports():
    ral = _block(unique_field_names=True, bare_field_ports=True).to_uvm_ral()
    assert 'r.add_hdl_path_slice("en", 0, 1);' in ral
    assert 'r.add_hdl_path_slice("evt_reg", 1, 1);' in ral


def test_child_path_defaults_to_name():
    assert 'irq0.configure(this, "irq0");' in _system().to_uvm_ral()


def test_child_path_override():
    assert 'irq0.configure(this, "u_irq.u_regs");' in _system(hdl_path="u_irq.u_regs").to_uvm_ral()
    assert 'irq0.configure(this, "");' in _system(hdl_path="").to_uvm_ral()


def test_yaml_round_trip(tmp_path):
    system = _system(hdl_path="u_irq.u_regs")
    system.children[0].obj.to_yaml(tmp_path / "irq.yaml")
    system.to_yaml(tmp_path / "soc.yaml")
    loaded = RegisterSystem.from_yaml(tmp_path / "soc.yaml")
    assert loaded.children[0].hdl_path == "u_irq.u_regs"
