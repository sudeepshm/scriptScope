from scriptscope.parser import parse_asm
from scriptscope.vm import Context, run


def execute(sig, pub=""):
    return run(parse_asm(sig), parse_asm(pub), Context())


def test_arithmetic_and_stack_operations():
    assert execute("OP_2 OP_3 OP_ADD", "OP_5 OP_EQUAL").ok
    assert execute("OP_1 OP_2 OP_SWAP OP_DROP").ok
    assert execute("OP_1 OP_DUP OP_EQUAL").ok
    assert execute("OP_1 OP_2 OP_OVER OP_DROP OP_DROP").ok


def test_nested_conditionals():
    assert execute("OP_1 OP_IF OP_0 OP_IF OP_0 OP_ELSE OP_1 OP_ENDIF OP_ELSE OP_0 OP_ENDIF").ok


def test_return_and_underflow_are_reasons():
    assert execute("OP_RETURN").reason == "OP_RETURN executed"
    assert "underflow" in execute("OP_DUP").reason


def test_unbalanced_branch():
    assert execute("OP_1 OP_IF OP_1").reason == "unbalanced OP_IF/OP_ENDIF"
