"""Deterministic teaching scenarios built around a fixed secp256k1 key."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass

from .opcodes import Op
from .parser import encode_num
from .vm import Context


FIXED_KEY = 1
DEFAULT_SIGHASH = hashlib.sha256(b"scriptscope fixed teaching digest").digest()


@dataclass(frozen=True)
class Preset:
    name: str
    description: str
    script_sig: list[Op]
    script_pubkey: list[Op]
    ctx: Context


def _key(secret: int) -> tuple[bytes, object]:
    try:
        from ecdsa import SECP256k1, SigningKey
        private = SigningKey.from_secret_exponent(secret, curve=SECP256k1)
        return private.verifying_key.to_string("compressed"), private
    except ImportError:
        from cryptography.hazmat.primitives.asymmetric import ec
        private = ec.derive_private_key(secret, ec.SECP256K1())
        point = private.public_key().public_numbers()
        pubkey = bytes([2 | (point.y & 1)]) + point.x.to_bytes(32, "big")
        return pubkey, private


def _sign(private: object, digest: bytes) -> bytes:
    try:
        from ecdsa import util
        der = private.sign_digest_deterministic(digest, sigencode=util.sigencode_der_canonize)
    except (ImportError, AttributeError):
        from cryptography.hazmat.primitives.asymmetric import ec, utils
        from cryptography.hazmat.primitives import hashes
        der = private.sign(digest, ec.ECDSA(utils.Prehashed(hashes.SHA256())))
    return der + b"\x01"


def _push(data: bytes) -> Op:
    return Op(0x4c if len(data) > 75 else len(data), data)


def all_presets() -> dict[str, Preset]:
    pub, key = _key(FIXED_KEY)
    ctx = Context(DEFAULT_SIGHASH, locktime=900000, sequence=0xfffffffe)
    sig = _sign(key, DEFAULT_SIGHASH)
    pkh = hashlib.new("ripemd160", hashlib.sha256(pub).digest()).digest()
    p2pkh = Preset("p2pkh", "Standard pay-to-pubkey-hash spend", [_push(sig), _push(pub)],
                   [Op(0x76), Op(0xa9), _push(pkh), Op(0x88), Op(0xac)], ctx)
    pub2, key2 = _key(2)
    pub3, key3 = _key(3)
    multi_sig1, multi_sig3 = _sign(key, DEFAULT_SIGHASH), _sign(key3, DEFAULT_SIGHASH)
    multisig = Preset("multisig_2of3", "Two signatures from keys one and three",
                      [Op(0), _push(multi_sig1), _push(multi_sig3)],
                      [Op(0x52), _push(pub), _push(pub2), _push(pub3), Op(0x53), Op(0xae)], ctx)
    preimage = b"scriptscope"
    hashlock = Preset("hashlock", "SHA256 preimage spend", [_push(preimage)],
                      [Op(0xa8), _push(hashlib.sha256(preimage).digest()), Op(0x87)], ctx)
    cltv = Preset("cltv", "Absolute locktime followed by a signature", [_push(sig)],
                  [_push(encode_num(800000)), Op(0xb1), Op(0x75), _push(pub), Op(0xac)], ctx)
    if_else = Preset("if_else", "Choose hashlock or locktime + signature branch",
                     [_push(sig), _push(preimage), Op(0x51)],
                     [Op(0x63), Op(0xa8), _push(hashlib.sha256(preimage).digest()), Op(0x87),
                      Op(0x67), Op(0x75), _push(encode_num(800000)), Op(0xb1), Op(0x75),
                      _push(pub), Op(0xac), Op(0x68)], ctx)
    return {p.name: p for p in (p2pkh, multisig, hashlock, cltv, if_else)}
