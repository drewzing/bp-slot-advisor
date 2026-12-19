"""Solver for the 4-slot slot machine in Blue Prince.

Rules as modeled:
  - Spin costs 1 gold and rolls all 4 slots.
  - Up to 3 single-slot rerolls per spin (advisor covers 1..5 left), 1 gold each, optional, same odds.
  - Payout is collected when the spin ends (the player stops or rerolls run out).
  - Coins: exactly 3 single = 3, 4 single = 5, exactly 3 triple = 9, 4 triple = 15. No mixing.
  - Clover: flat 10 each.
  - Net: 3 gold per snake, only when a snake is present. One net cancels every snake; multiple nets do not increase the payout of the net + snake combo.
  - Snake with no net: whole spin pays 0.
  - 2x: each 2x doubles (one 2x -> x2, two 2x -> x4, three 2x -> x8). Applies to coin,
    clover and net payouts (although a coin can have at most x2, a snake+net x4, and a clover x8)
  - 4 crowns: 100 (all 4 slots filled; no 2x slots available).
Objective: maximize expected gold.
"""
from functools import lru_cache
import csv
from itertools import combinations_with_replacement
import random
import sys

P = {
    "coin": 0.30, "blank": 0.27, "triple": 0.10, "2x": 0.10,
    "snake": 0.10, "crown": 0.08, "net": 0.04, "clover": 0.01,
}
SYMS = list(P)
REROLL_COST = 1
SPIN_COST = 1
MAX_REROLLS = 3          # game rule; used for the per-spin EV
TOOL_MAX_REROLLS = 5     # advisor and CSV cover 1..5 rerolls left


def score(hand):
    c = {s: hand.count(s) for s in SYMS}
    if c["crown"] == 4:
        return 100
    if c["snake"] and not c["net"]:
        return 0
    base = 0
    base += {3: 3, 4: 5}.get(c["coin"], 0)
    base += {3: 9, 4: 15}.get(c["triple"], 0)
    base += 10 * c["clover"]
    if c["net"] and c["snake"]:
        base += 3 * c["snake"]
    return base * (2 ** c["2x"])


def key(hand):
    return tuple(sorted(hand, key=SYMS.index))


@lru_cache(maxsize=None)
def value(hand, r):
    """Best expected gold collected from this state (reroll costs subtracted)."""
    stop = score(hand)
    if r == 0:
        return stop
    best = stop
    for s in set(hand):
        rest = list(hand)
        rest.remove(s)
        ev = sum(p * value(key(rest + [n]), r - 1) for n, p in P.items()) - REROLL_COST
        best = max(best, ev)
    return best


def options(hand, r):
    """List (action, EV) for every choice in a state, best first."""
    hand = key(hand)
    out = [("stop", score(hand))]
    if r:
        for s in sorted(set(hand), key=SYMS.index):
            rest = list(hand)
            rest.remove(s)
            ev = sum(p * value(key(rest + [n]), r - 1) for n, p in P.items()) - REROLL_COST
            out.append((f"reroll {s}", ev))
    # Equal EVs (within float noise) favor rerolling over stopping.
    return sorted(out, key=lambda x: (-round(x[1], 9), x[0] == "stop"))


def prob(hand):
    from math import factorial
    c = {s: hand.count(s) for s in set(hand)}
    m = factorial(4)
    for v in c.values():
        m //= factorial(v)
    pr = m
    for s in hand:
        pr *= P[s]
    return pr


ALL = [tuple(h) for h in combinations_with_replacement(SYMS, 4)]


def spin_ev():
    return spin_ev_for(MAX_REROLLS)


def no_reroll_ev():
    return sum(prob(h) * score(h) for h in ALL) - SPIN_COST


def simulate(n=1_000_000, seed=1):
    rng = random.Random(seed)
    w = [P[s] for s in SYMS]
    total = 0.0
    jackpots = 0
    rerolls_used = 0
    for _ in range(n):
        hand = rng.choices(SYMS, w, k=4)
        total -= SPIN_COST
        r = MAX_REROLLS
        while True:
            act, _ = options(hand, r)[0]
            if act == "stop":
                break
            sym = act.split(" ", 1)[1]
            hand = list(key(hand))
            hand.remove(sym)
            hand.append(rng.choices(SYMS, w)[0])
            total -= REROLL_COST
            r -= 1
            rerolls_used += 1
        s = score(hand)
        total += s
        jackpots += s == 100
    return total / n, jackpots / n, rerolls_used / n


def spin_ev_for(max_rerolls):
    """Expected gold per spin with best play and up to max_rerolls rerolls, after all costs."""
    return sum(prob(h) * value(h, max_rerolls) for h in ALL) - SPIN_COST


def write_csv(path):
    """Write the best and runner-up action for every hand and 1..TOOL_MAX_REROLLS rerolls left."""
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["slot1", "slot2", "slot3", "slot4", "rerolls_left", "current_payout",
                    "best_action", "best_ev", "runner_up", "runner_up_ev"])
        for h in ALL:
            for r in range(TOOL_MAX_REROLLS, 0, -1):
                (a1, e1), (a2, e2) = options(h, r)[:2]
                w.writerow([*h, r, score(h), a1, round(e1, 3), a2, round(e2, 3)])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--csv"]:
        # Usage: python slot_solver.py --csv [path]
        out = sys.argv[2] if len(sys.argv) > 2 else "slot_policy_full.csv"
        write_csv(out)
        print(f"Wrote {out}")
    elif sys.argv[1:2] == ["--machines"]:
        # Usage: python slot_solver.py --machines
        for r in range(TOOL_MAX_REROLLS + 1):
            print(f"{r} rerolls per spin: {spin_ev_for(r):+.4f} gold per spin")
    elif len(sys.argv) > 1:
        # Usage: python slot_solver.py coin coin snake blank [rerolls_left]
        args = sys.argv[1:]
        r = int(args[4]) if len(args) > 4 else MAX_REROLLS
        for a, ev in options(args[:4], r):
            print(f"{a:16s} {ev:8.3f}")
    else:
        print(f"EV per spin, optimal play: {spin_ev():.4f}")
        print(f"EV per spin, never reroll:  {no_reroll_ev():.4f}")
        print("Simulating 1,000,000 spins...")
        print("sim EV %.4f | jackpot rate %.5f | rerolls/spin %.3f" % simulate())
