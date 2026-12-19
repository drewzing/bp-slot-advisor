# Slot Machine Optimal Strategy

## Headline numbers
| Play style | Average payout per spin (after costs) |
|---|---|
| Optimal rerolls, 3 per spin | **+0.43** |
| Optimal rerolls, 5 per spin | **+0.80** |
| Never reroll | **−0.12** |

Under optimal play, a spin uses 0.85 rerolls on average. Reroll mechanics change jackpot odds from once every ~24,414 spins to once every ~1,280 spins. A 1,000,000 spin simulation matched the exact value (+0.433 vs +0.432).

## Rules modeled
- A spin costs 1 gold. You get up to 3 single-slot rerolls at 1 gold each. Rerolls are optional, and you can stop at any time.
- Coins pay only with exactly 3 or exactly 4 of the same kind. Single and triple coins do not mix.
- Each clover pays a flat 10.
- Each 2x doubles the payout (x2, x4, x8). It applies to coins, clovers and net payouts. 2x alone pays 0.
- A snake with no net zeroes the spin. A single net cancels every snake and pays 3 per snake.
- 4 crowns pay 100.

## Useful Generalizations
Each reroll costs 1 gold, so a reroll has to raise average payout by more than 1. The table below holds for almost every hand. When a case is close, check `slot_policy_full.csv`.
1. **3 crowns: always reroll the fourth slot,** even with only 1 reroll left. The fourth slot has an 8% chance at 100 gold, so each try is worth about +7 gold. This holds even when the fourth slot is a clover paying 10, as long as 2 or more rerolls remain.
2. **Snake killing a paying hand: reroll the snake.** Three coins plus a snake currently pays 0. Rerolling the snake gets the hand back to about 3.
3. **Stop on any paying hand of 3 to 6 gold.** Three coins plus a blank, four coins, three coins plus a 2x, and three triples plus a 2x are all stops. Rerolling can't add enough to cover the 1 gold cost.
4. **Three triple coins (9 gold): reroll the fourth slot with 2 or more rerolls left. Stop with 1 left.** That is a 10% chance at 15 and a 10% chance at 18.
5. **Clover in hand: reroll filler for a 2x or second clover with 2 or more rerolls left. Cash out with 1 left.** See "Clover: reroll for 2x?" below.
6. **With a net, a snake helps.** In coin, blank, 2x, net, the best play rerolls the blank to chase a snake, since a netted snake with 2x pays 6.
7. **Two of a kind (coins, triples, crowns): chase only with 2 or more rerolls, and only slightly.** These are close to break-even (+0.1 to +0.4 gold).
8. **Dead hands with no pairs or crowns: stop.** Four blanks, one lone snake, or 2x with nothing else all lose more by rerolling than by walking away.

## Clover: reroll for 2x?
Yes, with 2 or more rerolls left. Each 2x doubles the clover's 10. Reroll a filler slot (blank, coin, crown), never the clover or a 2x you already have. With 1 left, cash out. The snake zeroes out our run, so it is never worth risking a non-snake hand with 1 reroll remaining.

| Hand | 3 rerolls left | 2 left | 1 left |
|---|---|---|---|
| clover blank blank blank | reroll blank (10.29) | reroll blank (10.03) | stop (10) |
| clover 2x blank blank | reroll blank (22.71) | reroll blank (21.19) | stop (20) |
| clover 2x 2x blank | reroll blank (46.37) | reroll blank (43.34) | stop (40) |
| clover 2x 2x 2x | stop (80) | stop (80) | stop (80) |
| clover clover blank blank | reroll blank (22.44) | reroll blank (21.07) | stop (20) |
| clover snake blank blank | reroll snake (10.29) | reroll snake (10.03) | reroll snake (9.10) |

## Key cases
EV is the average payout collected from this point, after subtracting future reroll costs.

| Hand | 3 rerolls left | 2 left | 1 left |
|---|---|---|---|
| crown crown crown + anything | reroll the 4th (19.5) | reroll the 4th (13.6) | reroll the 4th (7.1) |
| crown crown crown clover | reroll clover (19.5) | reroll clover (13.6) | stop (10) |
| coin coin coin snake | reroll snake (3.0) | reroll snake (3.0) | reroll snake (2.7) |
| coin coin coin blank | stop (3) | stop (3) | stop (3) |
| coin coin coin 2x | stop (6) | stop (6) | stop (6) |
| triple triple triple blank | reroll blank (10.1) | reroll blank (9.6) | stop (9) |
| triple triple triple 2x | stop (18) | stop (18) | stop (18) |
| coin blank 2x clover | reroll coin (22.7) | reroll coin (21.2) | stop (20) |
| coin coin snake blank | reroll blank (0.36) | reroll blank (0.13) | stop (0) |
| crown crown blank blank | reroll blank (0.19) | stop (0) | stop (0) |
| blank blank blank blank | stop (0) | stop (0) | stop (0) |

## Files
- `index.html`: interactive advisor, live at https://drewzing.github.io/bp-slot-advisor/. Pick each slot's symbol and the rerolls left (1 to 5). It shows the best move and a plan for each possible result. It also opens from disk in any browser.
- `slot_solver.py`: exact solver and simulator. Run `python3 slot_solver.py` for the headline numbers. Run `python3 slot_solver.py crown crown crown snake 2` to rank every option for a specific hand and reroll count. It labels cashing out as "stop". Run `python3 slot_solver.py --machines` for the per-spin numbers at 0 to 5 rerolls, and `python3 slot_solver.py --csv` to regenerate the policy table.
- `slot_policy_full.csv`: all 330 hands × 1 to 5 rerolls left (1,650 rows), with the best action, its EV, and the runner-up. Ties favor the reroll for fun.
