# NHL Props, v1.2: live site (saves and blocked-shot unders)

Two bets only, the two markets that passed the backtest and the audit: **goalie saves under** and **blocked shots under**. Paper mode until each one proves itself live.

## New in v1.2

- **Sent = logged.** Every play sent to Discord goes straight into the tracker at the alert price and stays, even if the edge fades or you skip it.
- **One exception: a questionable top defenseman** (20+ minutes a night) on the player's team. The play is sent as ⏳ and isn't logged until he's ruled in or out.
- **Checks run all evening.** GitHub was skipping most of the 30-minute schedule (about 3 runs a day). One run now keeps checking until the last puck drop.

**Upgrading (5 minutes):** upload `index.html`, `README.md`, and the `scripts` and `tests` folders. Then open `.github/workflows/live.yml` → ✏️ → select all → paste the new `live.yml` → Commit. Do the same with `backtest.yml`. Your tracked plays are kept and converted on the next run. Don't upload anything into `data`.

## Your night

1. About an hour before puck drop, check Discord (**Final prices before puck drop**) or the **Plays** tab.
2. **Saves:** confirm the goalie is starting.
3. Find **the bet-at price or better** at any of your books. If the book has a different line, use that line's own price on the card.
   - Taking only some? Go down the list from #1. At DraftKings, plays ranked #1–8 returned +12.6% (491 bets) in the backtest and #9 or lower returned −3.6% (116).
4. Nothing to log. The tracker records every play by itself. **Save bet** is optional, if you also want your own bets here.

## Rules (frozen Dec 21, 2026)

| | |
|---|---|
| Bet | Under, EV ≥ 5% at DraftKings' price (from ESPN), 1u |
| Limit | None. Every qualifying play shows and counts, ranked by edge. ★ = nightly top 8, tracked separately |
| Tracker | Every play sent, graded at the price in the alert |
| Edge gone | The price moved after the alert. Don't bet it now, but the tracker keeps it |
| ⏳ Waiting | A defenseman averaging 20+ minutes on his team is questionable (ESPN *Day-To-Day*). Affects saves plays and other defensemen's blocks. **In:** logged if the edge is still 5%+. **Out:** the projection goes up (blocks 7%, saves 3%; less after his first missed game), then it's logged or removed. **No ruling by puck drop:** the box score decides the next morning |
| Void | Goalie doesn't start, or skater doesn't play |
| PAPER → LIVE | Tracker profitable over 100 saves plays / 50 blocked-shot plays, **and** z ≥ 2.0 for the DraftKings backtest plus the live plays still at 5%+ at puck drop (the way the backtest bet). Each market on its own |

## Backtest record

| | Saves under | Blocked shots under |
|---|---|---|
| All | +12.3% ± 2.4 (1,449 bets) | +11.2% ± 3.1 (1,290) |
| Without fall 2024 | +8.4% ± 4.4 (457) | +10.0% ± 3.4 (1,096) |
| DraftKings, Apr–Dec 2026 | +9.3% ± 5.3 (314) | +9.4% ± 6.1 (294) |

Expect less than this live. The 5% cutoff was picked after seeing these results, and in fall 2024 ESPN BET's saves lines ran 1–2 saves too high, which has since been fixed.

**Left out:** assists under (+7.3%, but only +2.8% without its 5 best players), shots on goal, points, power-play points and goals (no edge).

## How it works

```
Projection = Poisson regression on box scores from before today: ice time, per-minute rate, opponent, rink, home ice,
             back-to-backs, league level; corrected daily for league-wide drift
Anchor     = DraftKings' no-vig line, moved 63% (saves) / 49% (blocks) of the way to the projection. Refit on the 1st of each month
EV         = chance of the under x price - 1
```

`live.yml` checks every 30 minutes (every 15 when a game is within 90 minutes) from the first run GitHub starts that day until the last puck drop. `backtest.yml` runs on the 1st of each month: it adds new prices, refits the anchor and refreshes `reports/props_report.md`. The rules don't change.

## Troubleshooting

| Problem | Fix |
|---|---|
| Site says *data/site.json not found* | Run *Props live* once, and check Pages is on. |
| **data/live_model.json is missing** | Run *Props backtest* once. |
| *Updated* time is still from yesterday by early afternoon | GitHub skipped the morning starts. Tap ↻ Refresh, or run *Props live* once; it then keeps going all evening. |
| A *Props live* run shows as cancelled | Normal. ↻ Refresh replaces the run in progress. |
| **STOPPED: ESPN didn't answer** | The next run tries again. |
| ⚠ *Box scores stop at …* | The free box-score source is behind. Bet lightly until it clears. |
| Fails at **Save** (403) | **Settings → Actions → General → Workflow permissions → Read and write.** |

Tests: `python tests/replay.py` (live job vs. backtest on real nights), `python tests/night.py 2026-10-15` (a full evening), `python tests/test_espn_reader.py`.

Data: NHL box scores via [sportsdataverse-data](https://github.com/sportsdataverse/sportsdataverse-data), ESPN prop prices. For entertainment and research, not financial advice.
