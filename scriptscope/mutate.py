"""Seeded single-error mutations for preset demonstrations."""
from __future__ import annotations

import random
from dataclasses import replace

from .opcodes import Op
from .presets import Preset


def break_preset(preset: Preset, seed: int = 1) -> tuple[Preset, str]:
    name = preset.name
    if name == "p2pkh":
        sig = list(preset.script_sig)
        raw = bytearray(sig[0].data or b"\x01")
        raw[0] ^= 1
        sig[0] = Op(len(raw), bytes(raw))
        return replace(preset, script_sig=sig), "flipped one signature byte"
    if name == "hashlock":
        sig = list(preset.script_sig)
        raw = bytearray(sig[0].data or b"\x00")
        raw[0] ^= 1
        sig[0] = Op(len(raw), bytes(raw))
        return replace(preset, script_sig=sig), "changed one preimage byte"
    if name == "cltv":
        return replace(preset, ctx=replace(preset.ctx, locktime=700000)), "lowered tx locktime below CLTV"
    if name == "multisig_2of3":
        if random.Random(seed).randrange(2):
            pub = list(preset.script_pubkey)
            pub[1], pub[3] = pub[3], pub[1]
            return replace(preset, script_pubkey=pub), "swapped multisig pubkeys"
        return replace(preset, script_sig=list(preset.script_sig[1:])), "removed CHECKMULTISIG dummy element"
    sig = list(preset.script_sig)
    raw = bytearray(sig[1].data or b"\x00")
    raw[0] ^= 1
    sig[1] = Op(len(raw), bytes(raw))
    return replace(preset, script_sig=sig), "changed one hashlock preimage byte"


def divergence(valid: tuple, broken: tuple) -> int | None:
    for index, (left, right) in enumerate(zip(valid, broken)):
        if left.stack_after != right.stack_after or left.error != right.error:
            return index
    return min(len(valid), len(broken)) if len(valid) != len(broken) else None
