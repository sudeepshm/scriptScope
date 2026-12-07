import pytest

from scriptscope.opcodes import Op
from scriptscope.parser import decode_num, disassemble, encode_num, parse_asm, parse_hex, serialize


@pytest.mark.parametrize("n", [0, -1, 127, 128, -128, 255, 256])
def test_script_number_roundtrip(n):
    assert decode_num(encode_num(n)) == n


@pytest.mark.parametrize("size", [75, 76, 255, 256])
def test_push_edges(size):
    data = bytes(range(256))[:size]
    ops = [Op(0x4c if size > 75 else size, data)]
    assert parse_hex(serialize(ops).hex())[0].data == data


def test_hex_asm_roundtrip():
    ops = parse_asm("OP_DUP 0xdeadbeef OP_EQUAL")
    assert parse_hex(serialize(ops).hex()) == ops
    assert disassemble(ops) == "OP_DUP 0xdeadbeef OP_EQUAL"


def test_rejects_truncated_push():
    with pytest.raises(ValueError, match="exceeds"):
        parse_hex("03aabb")
