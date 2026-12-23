import pytest

from plane.lib.csr import Register, RegisterBlock, ROField, RWField, c_header, html


@pytest.fixture(autouse=True)
def restore_generators():
    saved = {m: dict(m.GENERATORS) for m in (html, c_header)}
    yield
    for m, table in saved.items():
        m.GENERATORS.clear()
        m.GENERATORS.update(table)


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


def test_html_field_row_generator_is_used_for_every_field(tmp_path):
    html.set_generator("field_row", lambda field: f"<tr><td>custom_{field.name}</td></tr>")
    html.generate_html(_block(), tmp_path)

    page = (tmp_path / "blocks" / "t.html").read_text()
    assert "custom_f" in page
    assert "custom_s" in page


def test_c_header_field_generator_is_used_for_every_field():
    c_header.set_generator("field", lambda fld, prefix, reg_upper, width: [f"/* custom {fld.name} */"])
    text = c_header.generate_c_header(_block())

    assert "/* custom f */" in text
    assert "/* custom s */" in text
    assert "T_R_F_OFFSET" not in text


def test_c_header_field_comment_generator_reaches_the_field_defines():
    c_header.set_generator("field_comment", lambda fld: f"/* note {fld.name} */")
    text = c_header.generate_c_header(_block())

    assert "/* note f */" in text
    assert "T_R_F_OFFSET" in text


@pytest.mark.parametrize("module", [html, c_header], ids=["html", "c_header"])
def test_replacing_a_generator_with_itself_keeps_the_output(module, tmp_path):
    def render():
        if module is html:
            module.generate_html(_block(), tmp_path)
            return (tmp_path / "blocks" / "t.html").read_text()
        return module.generate_c_header(_block())

    before = render()
    kind = next(iter(module.GENERATORS))
    module.set_generator(kind, module.GENERATORS[kind])

    assert render() == before


@pytest.mark.parametrize("module", [html, c_header], ids=["html", "c_header"])
def test_unknown_generator_kind_raises(module):
    with pytest.raises(ValueError, match="unknown .* generator 'nope'"):
        module.set_generator("nope", lambda: "")
