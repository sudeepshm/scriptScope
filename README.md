# ScriptScope

ScriptScope steps through a small subset of Bitcoin Script in the terminal. It is a
learning tool; it does not parse transactions, wallets, P2SH, or SegWit.

## Install

Use Python 3.11 or later. Install the three declared packages with
`python -m pip install ecdsa rich pytest`. From this folder, run commands with
`python -m scriptscope`.

## Examples

```text
python -m scriptscope preset list
python -m scriptscope preset run p2pkh --trace
python -m scriptscope preset run p2pkh --break --seed 1
python -m scriptscope disasm 76a988ac
python -m scriptscope run --sig '0x01 OP_1' --pubkey 'OP_DUP OP_EQUAL' --trace
```

The P2PKH preset runs seven opcodes: signature push, public key push, DUP, HASH160,
the expected hash push, EQUALVERIFY, and CHECKSIG. The trace shows the stack after
each instruction and ends with `PASS — top stack item is true`.

For signature scripts, `--sighash` supplies the 32-byte digest to verify. Presets use
a fixed teaching key and digest. `--step` waits for Enter between instructions; `r`
runs the rest, and `q` quits. `--trace` prints the complete trace without prompting.

## Tests

Run `pytest -q` from this folder.
