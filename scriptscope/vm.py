"""UI-free Bitcoin Script execution engine."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass

from .opcodes import CODE_TO_NAME, Op
from .parser import decode_num, encode_num
from .sighash import MockSighash


@dataclass(frozen=True)
class Context:
    sighash: bytes = bytes(32)
    locktime: int = 0
    sequence: int = 0xffffffff
    tx_version: int = 2


@dataclass(frozen=True)
class Step:
    index: int
    which_script: str
    op: Op
    stack_before: tuple[bytes, ...]
    stack_after: tuple[bytes, ...]
    altstack: tuple[bytes, ...]
    exec_branch_state: tuple[bool, ...]
    error: str | None = None
    explanation: str = ""
    skipped: bool = False


@dataclass(frozen=True)
class Result:
    ok: bool
    reason: str
    steps: tuple[Step, ...]


def cast_bool(value: bytes) -> bool:
    return any(byte != 0 for byte in value) and not (value[-1] == 0x80 and not any(value[:-1]))


def _verify(sig: bytes, pubkey: bytes, digest: bytes) -> bool:
    if len(sig) < 2:
        return False
    try:
        from ecdsa import SECP256k1, VerifyingKey, util
        key = VerifyingKey.from_string(pubkey, curve=SECP256k1)
        der = sig[:-1]
        r, s = util.sigdecode_der(der, SECP256k1.order)
        return key.verify_digest(util.sigencode_string(r, s, SECP256k1.order), digest,
                                 sigdecode=util.sigdecode_string)
    except ImportError:
        try:
            from cryptography.hazmat.primitives.asymmetric import ec, utils
            from cryptography.hazmat.primitives import hashes
            key = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256K1(), pubkey)
            key.verify(sig[:-1], digest, ec.ECDSA(utils.Prehashed(hashes.SHA256())))
            return True
        except Exception:
            return False
    except Exception:
        return False


def _hash(code: int, data: bytes) -> bytes:
    if code == 0xa8:
        return hashlib.sha256(data).digest()
    if code == 0xaa:
        return hashlib.sha256(hashlib.sha256(data).digest()).digest()
    if code == 0xa6:
        name = "ripemd160"
        try:
            return hashlib.new(name, data).digest()
        except ValueError as exc:
            raise RuntimeError("RIPEMD160 is unavailable in this Python build") from exc
    sha = hashlib.sha256(data).digest()
    try:
        return hashlib.new("ripemd160", sha).digest()
    except ValueError as exc:
        raise RuntimeError("RIPEMD160 is unavailable in this Python build") from exc


def _execute(op: Op, stack: list[bytes], alt: list[bytes], ctx: Context) -> str:
    if op.data is not None:
        stack.append(op.data)
        return f"pushed {len(op.data)}B"
    code = op.code
    if 0xa6 <= code <= 0xaf:
        return _execute_crypto(code, stack, ctx)
    if code in (0xb1, 0xb2):
        return _execute_locktime(code, stack, ctx)
    return _execute_basic(code, stack, alt)


def _execute_basic(code: int, stack: list[bytes], alt: list[bytes]) -> str:
    if code == 0:
        stack.append(b"")
    elif 0x51 <= code <= 0x60:
        stack.append(encode_num(code - 0x50))
    elif code == 0x4f:
        stack.append(encode_num(-1))
    elif code == 0x6a:
        raise RuntimeError("OP_RETURN executed")
    elif code == 0x69:
        if not cast_bool(_pop(stack)): raise RuntimeError("OP_VERIFY failed")
    elif code == 0x76:
        _need(stack, 1); stack.append(stack[-1])
    elif code == 0x75:
        _pop(stack)
    elif code == 0x7c:
        _need(stack, 2); stack[-1], stack[-2] = stack[-2], stack[-1]
    elif code == 0x78:
        _need(stack, 2); stack.append(stack[-2])
    elif code == 0x6e:
        _need(stack, 2); stack.extend(stack[-2:])
    elif code == 0x6b:
        alt.append(_pop(stack))
    elif code == 0x6c:
        stack.append(_pop(alt, "altstack"))
    elif code in (0x87, 0x88):
        a, b = _pop(stack), _pop(stack); equal = a == b
        if code == 0x88 and not equal: raise RuntimeError("OP_EQUALVERIFY failed")
        if code == 0x87: stack.append(encode_num(int(equal)))
    elif code in (0x91, 0x92):
        val = cast_bool(_pop(stack)); stack.append(encode_num(int(not val if code == 0x91 else val)))
    elif code in (0x93, 0x94, 0x9c, 0x9d, 0x9f, 0xa0):
        a, b = decode_num(_pop(stack)), decode_num(_pop(stack))
        result = {0x93: lambda: b + a, 0x94: lambda: b - a, 0x9c: lambda: b == a,
                  0x9d: lambda: b == a, 0x9f: lambda: b < a, 0xa0: lambda: b > a}[code]()
        if code == 0x9d and not result: raise RuntimeError("OP_NUMEQUALVERIFY failed")
        if code != 0x9d: stack.append(encode_num(int(result)))
    else:
        raise RuntimeError(f"unsupported opcode {CODE_TO_NAME.get(code, f'0x{code:02x}')}")
    return CODE_TO_NAME.get(code, f"0x{code:02x}") + " executed"


def _execute_crypto(code: int, stack: list[bytes], ctx: Context) -> str:
    if code in (0xa6, 0xa8, 0xa9, 0xaa):
        value = _pop(stack); hashed = _hash(code, value); stack.append(hashed)
        return f"popped <{len(value)}B>, pushed {CODE_TO_NAME[code]} = {len(hashed)}B"
    if code in (0xac, 0xad):
        pubkey, sig = _pop(stack), _pop(stack)
        valid = _verify(sig, pubkey, MockSighash(ctx.sighash).message_digest())
        if code == 0xad and not valid: raise RuntimeError("OP_CHECKSIGVERIFY failed")
        if code == 0xac: stack.append(encode_num(int(valid)))
    elif code in (0xae, 0xaf):
        n = decode_num(_pop(stack))
        if not 0 <= n <= 20: raise RuntimeError("CHECKMULTISIG pubkey count must be 0..20")
        _need(stack, n + 1); keys = [_pop(stack) for _ in range(n)][::-1]
        m = decode_num(_pop(stack))
        if not 0 <= m <= n: raise RuntimeError("CHECKMULTISIG signature count exceeds pubkey count")
        _need(stack, m + 1); sigs = [_pop(stack) for _ in range(m)][::-1]; _pop(stack, "CHECKMULTISIG dummy")
        valid = True
        cursor = 0
        for sig in sigs:
            while cursor < len(keys) and not _verify(sig, keys[cursor], ctx.sighash): cursor += 1
            if cursor == len(keys): valid = False; break
            cursor += 1
        if code == 0xaf and not valid: raise RuntimeError("OP_CHECKMULTISIGVERIFY failed")
        if code == 0xae: stack.append(encode_num(int(valid)))
    return CODE_TO_NAME[code] + " executed"


def _execute_locktime(code: int, stack: list[bytes], ctx: Context) -> str:
    if not stack: raise RuntimeError("stack underflow")
    required = decode_num(stack[-1], max_size=5)
    if required < 0: raise RuntimeError("CLTV/CSV operand must be nonnegative")
    if code == 0xb1:
        if (required < 500000000) != (ctx.locktime < 500000000): raise RuntimeError("CLTV: locktime type mismatch")
        if required > ctx.locktime: raise RuntimeError(f"CLTV: script requires {required}, tx locktime is {ctx.locktime}")
        if ctx.sequence == 0xffffffff: raise RuntimeError("CLTV: transaction input is final")
    else:
        if ctx.tx_version < 2: raise RuntimeError("CSV: transaction version is below 2")
        if ctx.sequence & (1 << 31): raise RuntimeError("CSV: transaction sequence disables relative locktime")
        if required & (1 << 22) != ctx.sequence & (1 << 22): raise RuntimeError("CSV: relative locktime type mismatch")
        if (required & 0xffff) > (ctx.sequence & 0xffff): raise RuntimeError(f"CSV: script requires {required & 0xffff}, tx sequence is {ctx.sequence & 0xffff}")
    return CODE_TO_NAME[code] + " executed"


def _need(stack: list[bytes], count: int) -> None:
    if len(stack) < count:
        raise RuntimeError(f"stack underflow: need {count}, have {len(stack)}")


def _pop(stack: list[bytes], label: str = "stack") -> bytes:
    _need(stack, 1)
    return stack.pop()


def run(script_sig: list[Op], script_pubkey: list[Op], ctx: Context) -> Result:
    stack: list[bytes] = []
    alt: list[bytes] = []
    steps: list[Step] = []
    for which, script in (("scriptSig", script_sig), ("scriptPubKey", script_pubkey)):
        branches: list[bool] = []
        for index, op in enumerate(script):
            before = tuple(stack); code = op.code; name = CODE_TO_NAME.get(code, f"0x{code:02x}")
            active = all(branches)
            error: str | None = None
            skipped = not active and code not in (0x63, 0x64, 0x67, 0x68)
            explanation = "skipped (inactive branch)" if skipped else ""
            if code in (0x63, 0x64):
                if active:
                    try:
                        condition = cast_bool(_pop(stack))
                        branches.append(condition if code == 0x63 else not condition)
                    except RuntimeError as exc:
                        error = str(exc)
                else:
                    branches.append(False)
                explanation = f"{name} opened branch"
            elif code == 0x67:
                if not branches: error = "OP_ELSE without OP_IF"
                else: branches[-1] = not branches[-1]
                explanation = "OP_ELSE toggled branch"
            elif code == 0x68:
                if not branches: error = "OP_ENDIF without OP_IF"
                else: branches.pop()
                explanation = "OP_ENDIF closed branch"
            elif active and not error:
                try: explanation = _execute(op, stack, alt, ctx)
                except Exception as exc: error = str(exc) or type(exc).__name__
            step = Step(index, which, op, before, tuple(stack), tuple(alt), tuple(branches), error, explanation, skipped)
            steps.append(step)
            if error: return Result(False, error, tuple(steps))
        if branches: return Result(False, "unbalanced OP_IF/OP_ENDIF", tuple(steps))
    if not stack: return Result(False, "final stack is empty", tuple(steps))
    return Result(cast_bool(stack[-1]), "top stack item is true" if cast_bool(stack[-1]) else "top stack item is false", tuple(steps))
