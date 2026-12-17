import json
import math


def rejects(cli, _root, _env, _binary):
    literals = ('0_1.0', '0_1e2', '+0_1.0', '-0_1e2', '0_0.3', '-0_0E+2', '00.1')
    errors = []
    for mode in ('--json', '--tagged'):
        for literal in literals:
            p = cli(mode, '-', data=f'x = {literal}\n'.encode())
            if not (p.returncode == 2 and not p.stdout and b'leading zeros in float' in p.stderr):
                errors.append((mode, literal, p))
    assert not errors, errors


def valid(cli, _root, _env, _binary):
    literals = ('0.1', '1_0.0', '1e0_2', '0e0_2', '-0.0', '-1_0.0')
    source = ''.join(f'x{i} = {lit}\n' for i, lit in enumerate(literals)).encode()
    for mode in ('--json', '--tagged'):
        p = cli(mode, '-', data=source)
        assert p.returncode == 0 and not p.stderr, p
        result = json.loads(p.stdout)
        assert len(result) == len(literals), result
        for i, lit in enumerate(literals):
            got = result[f'x{i}']
            if mode == '--tagged':
                assert got['type'] == 'float', got
                got = float(got['value'])
            assert isinstance(got, float), got
            expected = float(lit.replace('_', ''))
            assert got == expected and math.copysign(1, got) == math.copysign(1, expected), (mode, lit, got)


CASES = {'float-leading-zero-rejected': rejects, 'float-leading-zero-valid-controls': valid}
