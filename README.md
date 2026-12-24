# Blue Prince Casino Advisor
An unofficial best-move advisor and exact solver for the Casino room's slot machine in the game *Blue Prince*.

**Use it in the browser: https://drewzing.github.io/bp-slot-advisor/**
Pick the symbol showing in each of the 4 slots and how many rerolls you have left. The page tells you whether to reroll a slot or cash out, what to do after the reroll lands, and how every option ranks.

## Is the machine net positive?
Yes, if you reroll well. Here is the EV (expected value) per spin with best play, after the 1-gold spin and every reroll:

| Rerolls per spin | EV per spin |
|---|---|
| 3 (the usual machine) | **+0.43** |
| 5 | **+0.80** |
| Never reroll | **−0.12** |

The numbers above assume the below ruleset.

## Rules and odds modeled
- A spin costs 1 gold. Each reroll changes one slot and costs 1 gold. You can cash out at any time.
- Coins pay only for exactly 3 or 4 of one kind: single 3 / 5, triple 9 / 15. Single and triple coins do not mix.
- Each clover pays 10. Each 2x doubles coin, clover and net payouts (x2, x4, x8). 2x alone pays 0.
- A snake with no net zeroes out the spin. One net cancels every snake and pays 3 per snake.
- Four crowns ("Jackpot") pays 100.
- Odds per slot: coin 30%, blank 27%, triple coin 10%, 2x 10%, snake 10%, crown 8%, net 4%, clover 1%.
- To change a rule, edit `score()` in `slot_solver.py` and the matching `score()` in `index.html`

## Files
- `index.html` is the advisor. It is one self-contained file: open it from disk or use the link above.
- `slot_solver.py` is the exact solver and simulator. It needs Python 3 and nothing else.
  - `python slot_solver.py` prints the headline numbers and runs a 1,000,000-spin check.
  - `python slot_solver.py crown crown crown snake 2` ranks every option for one hand with 2 rerolls left.
  - `python slot_solver.py --machines` prints the EV per spin for 0 to 5 rerolls.
  - `python slot_solver.py --csv` regenerates `slot_policy_full.csv`.
- `slot_policy_full.csv` lists all 330 hands × 1 to 5 rerolls left: the best action, its EV, and the runner-up.
- `slot_strategy.md` gives the rules of thumb and key cases in prose.
- `preview.png` is the image shown when the page is linked.
- `tests/` checks that the page and the CSV agree, and what the page counts. Run `node --test` (Node only, no packages). GitHub runs it on every pull request and push to `main`, and checks that the CSV is what the solver writes.

## Usage counts
The public page counts visits and four actions with [GoatCounter](https://www.goatcounter.com): opening the advisor, picking a symbol, spending a reroll, and choosing 4 or 5 rerolls. A visit includes the site it came from (`https://www.reddit.com`, not the full address). It sets no cookies and never sends the hand. The GoatCounter site is shared with other projects, so action names start with `slots:`.

Nothing is sent from a copy at any other address or on disk, or when the browser sends Do Not Track or Global Privacy Control. To turn counting off, empty `SITE` in `index.html`.

## Undoing a bad release
GitHub Pages publishes `main`. Run `git revert <commit>` and push; the old page is back within minutes.

## Art and affiliation
This is a fan-made tool. It is not affiliated with or endorsed by Dogubomb or Raw Fury. The symbol artwork embedded in `index.html` and shown in `preview.png` is from *Blue Prince* and belongs to its owners. It is used here only to identify the symbols, and it is **not** covered by this repository's license. If you hold the rights and want it removed, open an issue and it will come down.

## License
The code and text are MIT licensed; see [LICENSE](LICENSE). The game artwork is excluded, as described above. The embedded Lexend Deca font is under the SIL Open Font License; see [OFL.txt](OFL.txt).
