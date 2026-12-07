"""Supported Bitcoin Script opcode definitions and push encoding."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Op:
    code: int
    data: bytes | None = None


_NAMES = {
    0x00: "OP_0", 0x4c: "OP_PUSHDATA1", 0x4d: "OP_PUSHDATA2",
    0x4f: "OP_1NEGATE", 0x63: "OP_IF", 0x64: "OP_NOTIF", 0x67: "OP_ELSE",
    0x68: "OP_ENDIF", 0x69: "OP_VERIFY", 0x6a: "OP_RETURN", 0x6b: "OP_TOALTSTACK",
    0x6c: "OP_FROMALTSTACK", 0x75: "OP_DROP", 0x76: "OP_DUP",
    0x78: "OP_OVER", 0x6e: "OP_2DUP", 0x7c: "OP_SWAP", 0x87: "OP_EQUAL",
    0x88: "OP_EQUALVERIFY", 0x91: "OP_NOT", 0x92: "OP_0NOTEQUAL", 0x93: "OP_ADD",
    0x94: "OP_SUB", 0x9c: "OP_NUMEQUAL", 0x9d: "OP_NUMEQUALVERIFY",
    0x9f: "OP_LESSTHAN", 0xa0: "OP_GREATERTHAN", 0xa8: "OP_SHA256",
    0xa6: "OP_RIPEMD160", 0xa9: "OP_HASH160", 0xaa: "OP_HASH256",
    0xac: "OP_CHECKSIG", 0xad: "OP_CHECKSIGVERIFY", 0xae: "OP_CHECKMULTISIG",
    0xaf: "OP_CHECKMULTISIGVERIFY", 0xb1: "OP_CHECKLOCKTIMEVERIFY",
    0xb2: "OP_CHECKSEQUENCEVERIFY",
}
_NAMES.update({0x50 + n: f"OP_{n}" for n in range(1, 17)})
NAME_TO_CODE = {name: code for code, name in _NAMES.items()}
CODE_TO_NAME = _NAMES


def encode_push(data: bytes) -> bytes:
    """Encode a data push using the shortest supported length prefix."""
    size = len(data)
    if size == 0:
        return b"\x00"
    if size <= 75:
        return bytes([size]) + data
    if size <= 255:
        return b"\x4c" + bytes([size]) + data
    if size <= 65535:
        return b"\x4d" + size.to_bytes(2, "little") + data
    raise ValueError("push data exceeds 65535 bytes")
