# NHL Props, v1.0: live site (saves and blocked-shot unders)

Two bets only, the two markets that passed the backtest and the audit: **goalie saves under** and **blocked shots under**. Paper mode until each one proves itself live.

## Upgrading from v0.1 (about 10 minutes)

1. **Upload.** Unzip, then **Add file → Upload files** → drag in `index.html`, `README.md` and the `scripts`, `tests` and `data` folders → **Commit**. They replace the old ones; your prices are kept.
2. **Add the live workflow.** **Add file → Create new file** → name it `.github/workflows/live.yml` → paste the contents of `live.yml` → **Commit**.
3. **Replace the backtest workflow.** Open `.github/workflows/backtest.yml` → ✏️ → select all → paste the new `backtest.yml` → **Commit**.
4. **Turn on the site.** **Settings → Pages** → *Deploy from a branch* → `main` / `(root)` → Save. The address is `https://<your-username>.github.io/NHL-Props/`.
5. **Discord.** New channel `nhl-props` → ⚙ → **Integrations → Webhooks → New Webhook → Copy URL**. In the repo: **Settings → Secrets and variables → Actions → New repository secret** → `DISCORD_WEBHOOK_URL` → paste.
6. **First run.** **Actions → Props live → Run workflow** (about 2 minutes). After that it runs by itself.
7. **Optional.** Site → **Settings**: unit size, sync and ↻ Refresh. Your NHL-Edge token works if you add this repo to it.

## Your night

1. About an hour before puck drop, check Discord (**Final prices before puck drop**) or the **Plays** tab.
2. **Saves:** confirm the goalie is starting.
3. Find **the bet-at price or better** at any of your books. If the book has a different line, use that line's own price on the card.
   - Taking only some? Go down the list from #1. At DraftKings, plays ranked #1–8 returned +12.6% (491 bets) in the backtest and #9 or lower returned −3.6% (116).
4. **Save bet** with your line and price, or **Skip…**. Grading is automatic the next morning.

## Rules (frozen Dec 21, 2026)

| | |
|---|---|
| Bet | Under, EV ≥ 5% at DraftKings' price (from ESPN), 1u |
| Limit | None. Every qualifying play shows and counts, ranked by edge. ★ = nightly top 8, tracked separately |
| Faded | The edge disappeared before puck drop. Not counted |
| Graded at | The last DraftKings price seen before puck drop |
| Void | Goalie doesn't start, or skater doesn't play |
| PAPER → LIVE | Tracker profitable over 100 saves plays / 50 blocked-shot plays, **and** DraftKings backtest + tracker z ≥ 2.0. Each market on its own |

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

`live.yml` runs every 30 minutes from about 8 AM to 10:40 PM CT. `backtest.yml` runs on the 1st of each month: it adds new prices, refits the anchor and refreshes `reports/props_report.md`. The rules don't change.

## Troubleshooting

| Problem | Fix |
|---|---|
| Site says *data/site.json not found* | Do step 6, and check Pages is on. |
| **data/live_model.json is missing** | Upload the `data` folder from the zip, or run *Props backtest* once. |
| **STOPPED: ESPN didn't answer** | The next run tries again. |
| ⚠ *Box scores stop at …* | The free box-score source is behind. Bet lightly until it clears. |
| Fails at **Save** (403) | **Settings → Actions → General → Workflow permissions → Read and write.** |

Tests: `python tests/replay.py` (live job vs. backtest on real nights), `python tests/night.py 2026-10-15` (a full evening), `python tests/test_espn_reader.py`.

Data: NHL box scores via [sportsdataverse-data](https://github.com/sportsdataverse/sportsdataverse-data), ESPN prop prices. For entertainment and research, not financial advice.
