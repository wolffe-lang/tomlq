import json
import math


def overflow(cli, _root, _env, _binary):
    for mode in ("--json", "--tagged"):
        for literal in ("1e999", "+1e99999999999", "-1e999", "1.7976931348623159e308"):
            p = cli(mode, "-", data=f"x = {literal}\n".encode())
            assert p.returncode == 2 and not p.stdout, (mode, literal, p)
            assert b"tomlq: -:1:" in p.stderr and b"out of range" in p.stderr, (mode, literal, p)


def values(cli, literals):
    source = "".join(f"v{i} = {literal}\n" for i, literal in enumerate(literals)).encode()
    for mode in ("--json", "--tagged"):
        p = cli(mode, "-", data=source)
        assert p.returncode == 0 and not p.stderr, (mode, p)
        result = json.loads(p.stdout)
        for i, literal in enumerate(literals):
            got = result[f"v{i}"]
            if mode == "--tagged":
                assert got["type"] == "float", got
                got = float(got["value"])
            else:
                assert isinstance(got, float), got
            expected = float(literal)
            assert got == expected and math.copysign(1, got) == math.copysign(1, expected), (mode, literal, got)


def boundaries(cli, _root, _env, _binary):
    values(cli, ["1.7976931348623157e308", "-1.7976931348623157e308", "5e-324", "-5e-324"])


def underflow(cli, _root, _env, _binary):
    values(cli, ["1e-999", "-1e-999", "0e99999999999", "-0.0"])


CASES = {"float-overflow": overflow, "float-boundaries": boundaries, "float-underflow": underflow}
