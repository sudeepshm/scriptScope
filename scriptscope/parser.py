"""Script hex and assembly parsing, disassembly, and script numbers."""
from __future__ import annotations

from .opcodes import CODE_TO_NAME, NAME_TO_CODE, Op, encode_push


def parse_hex(script_hex: str) -> list[Op]:
    try:
        raw = bytes.fromhex(script_hex)
    except ValueError as exc:
        raise ValueError(f"invalid script hex: {exc}") from exc
    ops: list[Op] = []
    pos = 0
    while pos < len(raw):
        code = raw[pos]
        pos += 1
        if 1 <= code <= 75:
            size = code
        elif code == 0x4c:
            if pos >= len(raw):
                raise ValueError("truncated OP_PUSHDATA1 length")
            size, pos = raw[pos], pos + 1
        elif code == 0x4d:
            if pos + 2 > len(raw):
                raise ValueError("truncated OP_PUSHDATA2 length")
            size, pos = int.from_bytes(raw[pos:pos + 2], "little"), pos + 2
        else:
            if code not in CODE_TO_NAME:
                raise ValueError(f"unknown opcode 0x{code:02x}")
            ops.append(Op(code))
            continue
        if pos + size > len(raw):
            raise ValueError(f"push of {size} bytes exceeds script length")
        ops.append(Op(code, raw[pos:pos + size]))
        pos += size
    return ops


def parse_asm(asm: str) -> list[Op]:
    ops: list[Op] = []
    for token in asm.split():
        upper = token.upper()
        if upper in NAME_TO_CODE:
            ops.append(Op(NAME_TO_CODE[upper]))
        elif token.startswith("0x"):
            try:
                data = bytes.fromhex(token[2:])
            except ValueError as exc:
                raise ValueError(f"invalid data push {token!r}") from exc
            ops.extend(parse_hex(encode_push(data).hex()))
        else:
            raise ValueError(f"unknown assembly token {token!r}")
    return ops


def serialize(ops: list[Op]) -> bytes:
    out = bytearray()
    for op in ops:
        if op.data is not None:
            out.extend(encode_push(op.data))
        else:
            out.append(op.code)
    return bytes(out)


def disassemble(ops: list[Op]) -> str:
    parts = []
    for op in ops:
        if op.data is not None:
            parts.append("0x" + op.data.hex())
        elif 0x51 <= op.code <= 0x60:
            parts.append(f"OP_{op.code - 0x50}")
        else:
            parts.append(CODE_TO_NAME.get(op.code, f"OP_UNKNOWN_{op.code:02X}"))
    return " ".join(parts)


def encode_num(value: int) -> bytes:
    """Encode a minimally encoded Bitcoin Script sign-magnitude number."""
    if value == 0:
        return b""
    negative = value < 0
    absolute = abs(value)
    result = bytearray()
    while absolute:
        result.append(absolute & 0xff)
        absolute >>= 8
    if result[-1] & 0x80:
        result.append(0x80 if negative else 0)
    elif negative:
        result[-1] |= 0x80
    return bytes(result)


def decode_num(data: bytes, max_size: int = 4, minimal: bool = True) -> int:
    if len(data) > max_size:
        raise ValueError(f"script number exceeds {max_size} bytes")
    if minimal and data and (data[-1] & 0x7f) == 0 and (len(data) == 1 or not data[-2] & 0x80):
        raise ValueError("non-minimally encoded script number")
    if not data:
        return 0
    raw = bytearray(data)
    negative = bool(raw[-1] & 0x80)
    raw[-1] &= 0x7f
    value = int.from_bytes(raw, "little")
    return -value if negative else value
