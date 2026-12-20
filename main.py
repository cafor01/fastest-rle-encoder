"""Fastest Run-Length Encoder: reads one lowercase line from the input dir,
writes its run-length encoding to the output dir under the same case id."""

import os

ALPHABET = 'abcdefghijklmnopqrstuvwxyz'
TABLE = {ord(c): c + '1' for c in ALPHABET}
COUNTS = tuple(map(str, range(1000)))
CLEN = 1000


def encode(data):
    s = data.rstrip(b'\r\n').decode('ascii')
    n = len(s)
    if not n:
        return b''
    c0 = s[0]
    # Fast path: the whole line is one run.
    if s.count(c0) == n:
        return (c0 + str(n)).encode('ascii')
    # Fast path: every run has length 1, so map each letter to letter + '1'.
    if not any(map(str.__eq__, s, s[1:])):
        return s.translate(TABLE).encode('ascii')
    # General path: one tight Python loop, locals only, precomputed counts.
    out = []
    ap = out.append
    last = c0
    cnt = 0
    counts = COUNTS
    clen = CLEN
    _str = str
    for c in s:
        if c == last:
            cnt += 1
        else:
            ap(last)
            ap(counts[cnt] if cnt < clen else _str(cnt))
            last = c
            cnt = 1
    ap(last)
    ap(counts[cnt] if cnt < clen else _str(cnt))
    return ''.join(out).encode('ascii')


def main():
    inp = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    names = os.listdir(inp)
    name = names[0]
    if not name.endswith('.in'):
        for candidate in names:
            if candidate.endswith('.in'):
                name = candidate
                break
    cid = name[:-3] if name.endswith('.in') else os.path.splitext(name)[0]
    os.makedirs(outdir, exist_ok=True)
    with open(inp + '/' + name, 'rb') as f:
        data = f.read()
    answer = encode(data)
    with open(outdir + '/' + cid + '.out', 'wb') as f:
        f.write(answer)


main()
