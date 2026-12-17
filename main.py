import os
import sys
sys.setrecursionlimit(10000)

# Futoshiki solver: bitmask domains, queue-driven propagation
# (singleton elimination in row/col + inequality bound trimming,
# which is full arc consistency for <), hidden singles, MRV branching.

_STRUCT = {}


def _struct(n):
    s = _STRUCT.get(n)
    if s is None:
        peers = []
        for r in range(n):
            for c in range(n):
                p = [r * n + j for j in range(n) if j != c]
                p += [i * n + c for i in range(n) if i != r]
                peers.append(p)
        units = [[r * n + j for j in range(n)] for r in range(n)]
        units += [[i * n + c for i in range(n)] for c in range(n)]
        s = (peers, units)
        _STRUCT[n] = s
    return s


def solve(n, grid, ineq):
    nn = n * n
    full = (1 << n) - 1
    peers, units = _struct(n)
    smaller = [[] for _ in range(nn)]  # cells that must be < this cell
    larger = [[] for _ in range(nn)]   # cells that must be > this cell
    for a, b in ineq:
        larger[a].append(b)
        smaller[b].append(a)
    deg = [len(smaller[i]) + len(larger[i]) for i in range(nn)]

    # initial domains from inequality chain lengths (longest path in DAG)
    lo = [1] * nn
    hi = [n] * nn
    order = list(range(nn))
    for _ in range(nn):
        changed = False
        for a, b in ineq:
            if lo[b] < lo[a] + 1:
                lo[b] = lo[a] + 1
                changed = True
            if hi[a] > hi[b] - 1:
                hi[a] = hi[b] - 1
                changed = True
        if not changed:
            break
    dom0 = []
    for i in range(nn):
        g = grid[i]
        if g:
            dom0.append(1 << (g - 1))
        else:
            dom0.append(full & ~((1 << (lo[i] - 1)) - 1) & ((1 << hi[i]) - 1))

    def propagate(dom, stack):
        inq = bytearray(nn)
        for i in stack:
            inq[i] = 1
        while stack:
            i = stack.pop()
            inq[i] = 0
            m = dom[i]
            if m == 0:
                return False
            if m & (m - 1) == 0:
                nmask = ~m
                for j in peers[i]:
                    d = dom[j]
                    nd = d & nmask
                    if nd != d:
                        if nd == 0:
                            return False
                        dom[j] = nd
                        if not inq[j]:
                            inq[j] = 1
                            stack.append(j)
            # i < b  =>  b > min(i)
            mn = (m & -m).bit_length()  # min value
            if mn > 1 or larger[i]:
                keep = ~((1 << mn) - 1)
                for b in larger[i]:
                    d = dom[b]
                    nd = d & keep
                    if nd != d:
                        if nd == 0:
                            return False
                        dom[b] = nd
                        if not inq[b]:
                            inq[b] = 1
                            stack.append(b)
            # a < i  =>  a < max(i)
            mx = m.bit_length()  # max value
            if smaller[i]:
                keep = (1 << (mx - 1)) - 1
                for a in smaller[i]:
                    d = dom[a]
                    nd = d & keep
                    if nd != d:
                        if nd == 0:
                            return False
                        dom[a] = nd
                        if not inq[a]:
                            inq[a] = 1
                            stack.append(a)
        return True

    def hidden_singles(dom):
        # returns list of cells assigned, or None on contradiction
        assigned = []
        for unit in units:
            once = 0
            twice = 0
            for i in unit:
                m = dom[i]
                twice |= once & m
                once |= m
            if once != full:
                return None
            hidden = once & ~twice
            if hidden:
                for i in unit:
                    m = dom[i]
                    h = m & hidden
                    if h and m != h:
                        if h & (h - 1):
                            return None
                        dom[i] = h
                        assigned.append(i)
        return assigned

    def search(dom, depth):
        # propagate + hidden singles to fixed point
        while True:
            if not propagate(dom, [i for i in range(nn) if depth == 0] if depth == 0 else _seed):
                return None
            hs = hidden_singles(dom)
            if hs is None:
                return None
            if not hs:
                break
            _seed[:] = hs
            depth = -1  # reuse seed path
        # MRV branch
        best = -1
        best_cnt = 99
        best_deg = -1
        for i in range(nn):
            m = dom[i]
            if m & (m - 1):
                cnt = m.bit_count()
                if cnt < best_cnt or (cnt == best_cnt and deg[i] > best_deg):
                    best = i
                    best_cnt = cnt
                    best_deg = deg[i]
                    if cnt == 2 and deg[i] >= 4:
                        pass
        if best < 0:
            return dom
        m = dom[best]
        while m:
            bit = m & -m
            m ^= bit
            nd = dom[:]
            nd[best] = bit
            _seed[:] = [best]
            r = search(nd, 1)
            if r is not None:
                return r
        return None

    _seed = list(range(nn))
    sol = search(dom0, 0)
    return [sol[i].bit_length() for i in range(nn)]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    data = None
    try:
        for f in os.listdir(in_dir):
            if f.endswith(".in"):
                name = f
                break
    except OSError:
        name = None
    if name is not None:
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
    else:
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]; pos += 1
    out_lines = []
    for _ in range(t):
        n = nums[pos]; k = nums[pos + 1]; pos += 2
        nn = n * n
        grid = nums[pos:pos + nn]; pos += nn
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos], nums[pos + 1], nums[pos + 2], nums[pos + 3]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        sol = solve(n, grid, ineq)
        for r in range(n):
            out_lines.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    text = "\n".join(out_lines) + "\n"
    if name is not None:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
