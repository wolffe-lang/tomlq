def malformed(cli, _root, _env, _binary):
    source = b'a=[7]\nb=8\n'
    for path in ('a[0', 'b.', 'a[]', 'a[-1]', 'a[0]x', 'a..x', 'missing.',
                 'a[0].', 'b[0', '"bad\\q"'):
        p = cli(path, "-", data=source)
        assert p.returncode == 2 and not p.stdout and b"invalid path" in p.stderr, (path, p)


def quoted(cli, _root, _env, _binary):
    source = ('"a\\\"b"=1\n"a"=2\n"a\\\\b"=3\n""=4\n'
              '"雪"={""=5, "a.b"=[6]}\n').encode()
    for path, expected in [(r'"a\"b"', b"1\n"), (r'"a"', b"2\n"), (r'"a\\b"', b"3\n"),
                           (r'""', b"4\n"), (r".'雪'.''", b"5\n"), (r'."雪"."a.b"[0]', b"6\n")]:
        p = cli(path, "-", data=source)
        assert (p.returncode, p.stdout, p.stderr) == (0, expected, b""), (path, p)


def ordinary(cli, _root, _env, _binary):
    source = b'a=[{ "b c"=9 }]\n'
    p = cli('.a[0]."b c"', "-", data=source)
    assert (p.returncode, p.stdout, p.stderr) == (0, b"9\n", b""), p
    p = cli('.a[0].missing', "-", data=source)
    assert p.returncode == 1 and not p.stdout and b"not found" in p.stderr, p
    p = cli('.', "-", data=source)
    assert (p.returncode, p.stdout, p.stderr) == (0, b'{"a":[{"b c":9}]}\n', b""), p


CASES = {"path-malformed": malformed, "path-quoted": quoted, "path-ordinary": ordinary}
