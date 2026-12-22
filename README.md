# NHL Props, Phase 1: backtest (v0.1)

One GitHub run answers: **which NHL prop markets, if any, can be beaten?** It is free, with no API keys. No website gets built until a market passes.

## Setup (about 10 minutes, then one run)

1. **Create the repo.** GitHub → **New repository** → name it `NHL-Props` → **Public** → Create.
2. **Upload.** Unzip, then **Add file → Upload files** → drag in `README.md`, `requirements.txt`, `.gitignore`, and the `scripts` and `tests` folders → **Commit**.
3. **Add the workflow.** `.github` usually won't drag in, so: **Add file → Create new file** → name it `.github/workflows/backtest.yml` → paste the contents of `backtest.yml` → **Commit**.
4. **Permissions.** **Settings → Actions → General → Workflow permissions → Read and write → Save.**
5. **Run it.** **Actions → Props backtest → Run workflow** → leave the box unticked → **Run**.
6. **Read it.** Open `reports/props_report.md`. The same report is at the bottom of the run's page.

**Send Claude:** the whole `props_report.md`. If a step fails, send the last 15 lines of its log.

## What gets tested

| Market | Sides | Prices available |
|---|---|---|
| Blocked shots, saves, assists, points | Over and under | Both eras |
| Shots on goal | Over and under | Mostly from fall 2025 |
| Power-play points, anytime goal | Over and under at ESPN BET, over only at DraftKings | Both eras |

| Era | Dates | Book |
|---|---|---|
| ESPN BET 2024-25 | Feb 22, 2024 – Jun 2025 | ESPN BET (now theScore Bet) |
| ESPN BET fall 2025 | Oct – Dec 1, 2025 | ESPN BET |
| *Gap* | Dec 2, 2025 – Apr 15, 2026 | ESPN has no props |
| DraftKings 2026 | Apr 16, 2026 – yesterday | DraftKings |

## How it works

```
Projection  = Poisson regression on ice time, per-minute rate (long + recent form), opponent allowed by position,
              rink scoring habits, league level, home ice and back-to-backs. Fitted on earlier seasons only, then
              corrected daily for league-wide drift. Saves use opponent shots x own shots allowed x goalie save %.
Probability = negative binomial (saves: the real spread of past results around the projection)
Anchored    = no-vig line, moved toward the model by a weight refitted monthly on earlier months only
Bet         = anchored EV of 3 / 5 / 8 / 12%+, or model-only EV of 10%+. 1u each, at ESPN's last price
```

**PROVEN** = profitable at ESPN BET *and* DraftKings, 300+ bets, z ≥ 2.5. **PROMISING** = profitable at both, z ≥ 1.5.

## Known limits

- **One book's price.** Real results with seven books to shop should be somewhat better. The report doesn't assume that.
- **Last prices only.** ESPN's 2024-25 *opening* prices contain in-game odds, so they are never used. Section 6 checks the last prices for the same problem.
- **Starting goalies and lineups** are taken as known, since you bet close to puck drop.
- **Not in the model yet:** power-play role, linemates, injuries to teammates, game totals.

## Troubleshooting

| Problem | Fix |
|---|---|
| Fails at **Check repo layout** | The message names the missing file. Upload it into that folder. |
| **STOPPED: ESPN didn't answer** | Run it again later. Finished dates are kept. |
| Warning: *N dates failed* | Run it again; it only fetches what's missing. |
| Fails at **Save prices** (403) | Redo step 4. |

Offline tests: `python tests/test_espn_reader.py`. `tests/mock_props.py` writes FAKE prices into `data/`; never run it in your repo.

Data: NHL box scores via [sportsdataverse-data](https://github.com/sportsdataverse/sportsdataverse-data), ESPN prop prices. For entertainment and research, not financial advice.
