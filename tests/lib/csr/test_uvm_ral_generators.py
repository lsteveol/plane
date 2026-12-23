import pytest

from plane.lib.csr import Register, RegisterBlock, ROField, RWField, uvm_ral


@pytest.fixture(autouse=True)
def restore_generators():
    saved = dict(uvm_ral.GENERATORS)
    yield
    uvm_ral.GENERATORS.clear()
    uvm_ral.GENERATORS.update(saved)


def _block():
    return RegisterBlock(
        name="t",
        registers=[
            Register(
                name="r",
                offset=0,
                fields=[RWField(name="f", width=4, offset=0), ROField(name="s", width=1, offset=4)],
            )
        ],
    )


def test_field_generator_is_used_for_every_field():
    def vol_field(fld):
        return (
            f"  rand vol_reg_field {fld.name};",
            f'    {fld.name} = vol_reg_field::type_id::create("{fld.name}");',
        )

    uvm_ral.set_generator("field", vol_field)
    ral = _block().to_uvm_ral()

    assert "rand vol_reg_field f;" in ral
    assert "rand vol_reg_field s;" in ral
    assert "uvm_reg_field" not in ral.replace("vol_reg_field", "")


def test_register_generator_is_used():
    default = uvm_ral.GENERATORS["register"]

    def vol_register(reg, block_name, width):
        return default(reg, block_name, width).replace("extends uvm_reg;", "extends vol_reg;")

    uvm_ral.set_generator("register", vol_register)
    ral = _block().to_uvm_ral()

    assert "class t_r extends vol_reg;" in ral
    assert "extends uvm_reg;" not in ral


def test_unreplaced_generators_keep_their_output():
    before = _block().to_uvm_ral()
    uvm_ral.set_generator("field", uvm_ral.GENERATORS["field"])

    assert _block().to_uvm_ral() == before


def test_unknown_generator_kind_raises():
    with pytest.raises(ValueError, match="unknown RAL generator 'nope'"):
        uvm_ral.set_generator("nope", lambda: "")
