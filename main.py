"""Fastest Run-Length Encoder: reads one lowercase line from the input dir,
writes its run-length encoding to the output dir under the same case id."""

import os
from operator import eq

COUNTS = tuple(map(str, range(1000)))
CLEN = 1000


def encode(data):
    d = data.rstrip(b'\r\n')
    n = len(d)
    if not n:
        return b''
    b0 = d[0]
    # Fast path: the whole line is one run. Sample a few positions first so
    # multi-run lines skip the full count scan almost every time.
    if (d[-1] == b0 and d[n >> 1] == b0 and d[n >> 2] == b0
            and d[(3 * n) >> 2] == b0 and d.count(b0) == n):
        return d[:1] + str(n).encode('ascii')
    # Fast path: every run has length 1, so interleave the letters with '1's.
    # Walk neighbours with a second iterator (no input-sized slice copy); the
    # C-level map exits at the first repeated neighbour on general lines.
    it = iter(d)
    next(it)
    if not any(map(eq, d, it)):
        out = bytearray(b'1') * (2 * n)
        out[::2] = d
        return out
    # General path: one tight Python loop, locals only, precomputed counts.
    s = d.decode('ascii')
    out = []
    ap = out.append
    last = s[0]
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
