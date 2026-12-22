# NHL props backtest: **PASS**

Prices: Feb 20, 2024 to Dec 20, 2026 · 3,004 games · 269,661 graded props · every bet 1u at ESPN's last price, one sportsbook.

**PROVEN** = profitable at ESPN BET *and* DraftKings, 300+ bets, z ≥ 2.5. **PROMISING** = profitable at both, z ≥ 1.5. 34 rules were tested, so luck alone would produce about 0.2 with z ≥ 2.5 if the true ROI were zero.

## 1. Rules that passed

| Market        | Side   | Rule   | Verdict   | Bets   | Win %   | ROI          | z   | ESPN BET 2024-25   | ESPN BET fall 2025   | DraftKings 2026   |
|:--------------|:-------|:-------|:----------|:-------|:--------|:-------------|:----|:-------------------|:---------------------|:------------------|
| Goalie saves  | under  | EV5    | PROVEN    | 1,438  | 59.9%   | +12.4% ± 2.4 | 5.2 | +13.4% (1,115)     | -10.7% (11)          | +9.4% (312)       |
| Goalie saves  | under  | EV8    | PROVEN    | 946    | 60.4%   | +13.4% ± 2.9 | 4.6 | +16.1% (754)       | -33.3% (3)           | +3.6% (189)       |
| Goalie saves  | under  | EV3    | PROVEN    | 1,813  | 58.2%   | +9.2% ± 2.1  | 4.4 | +11.4% (1,362)     | +16.3% (25)          | +1.9% (426)       |
| Goalie saves  | under  | PURE10 | PROVEN    | 839    | 60.3%   | +13.1% ± 3.1 | 4.2 | +15.9% (665)       | -100.0% (2)          | +3.5% (172)       |
| Blocked shots | under  | EV5    | PROVEN    | 1,285  | 53.0%   | +11.1% ± 3.1 | 3.6 | +13.6% (850)       | -0.7% (140)          | +9.6% (295)       |
| Blocked shots | under  | PURE10 | PROVEN    | 2,468  | 52.2%   | +7.3% ± 2.2  | 3.3 | +7.9% (1,923)      | +1.4% (187)          | +6.9% (358)       |
| Blocked shots | under  | EV3    | PROVEN    | 2,773  | 51.4%   | +6.7% ± 2.1  | 3.2 | +7.7% (1,934)      | +4.4% (376)          | +4.3% (463)       |
| Assists       | under  | PURE10 | PROVEN    | 916    | 63.1%   | +7.6% ± 2.9  | 2.6 | +7.4% (425)        | -6.1% (115)          | +12.0% (376)      |
| Assists       | under  | EV3    | PROMISING | 447    | 57.7%   | +7.2% ± 4.6  | 1.5 | +5.5% (291)        | -10.7% (32)          | +15.7% (124)      |

## 2. Betting every line blind (no model)

| Market            | Side   | Bets    | ROI          | ESPN BET 2024-25   | ESPN BET fall 2025   | DraftKings 2026   |
|:------------------|:-------|:--------|:-------------|:-------------------|:---------------------|:------------------|
| Shots on goal     | over   | 17,626  | -9.0% ± 0.8  | -18.1% (854)       | -5.7% (5,358)        | -9.9% (11,414)    |
| Shots on goal     | under  | 17,626  | -3.8% ± 0.8  | +6.8% (854)        | -5.6% (5,358)        | -3.8% (11,414)    |
| Blocked shots     | over   | 11,525  | -14.1% ± 0.9 | -14.4% (8,263)     | -14.1% (1,817)       | -12.6% (1,445)    |
| Blocked shots     | under  | 11,525  | +1.6% ± 0.9  | +2.4% (8,263)      | +0.6% (1,817)        | -1.5% (1,445)     |
| Goalie saves      | over   | 5,829   | -12.5% ± 1.2 | -15.6% (3,757)     | -4.7% (759)          | -8.1% (1,313)     |
| Goalie saves      | under  | 5,829   | -0.5% ± 1.2  | +2.8% (3,757)      | -7.4% (759)          | -5.8% (1,313)     |
| Assists           | over   | 49,679  | -12.3% ± 0.7 | -12.0% (29,609)    | -10.5% (6,558)       | -13.8% (13,512)   |
| Assists           | under  | 49,679  | -3.8% ± 0.4  | -3.6% (29,609)     | -4.9% (6,558)        | -3.7% (13,512)    |
| Points            | over   | 49,096  | -7.9% ± 0.6  | -7.9% (29,200)     | -5.3% (6,414)        | -9.4% (13,482)    |
| Points            | under  | 49,096  | -5.3% ± 0.6  | -5.1% (29,200)     | -6.5% (6,414)        | -5.2% (13,482)    |
| Power-play points | over   | 31,083  | -14.6% ± 1.5 | -13.0% (19,899)    | -16.4% (4,455)       | -18.1% (6,729)    |
| Power-play points | under  | 25,590  | -3.5% ± 0.5  | -3.8% (19,899)     | -2.5% (4,455)        | -2.5% (1,236)     |
| Anytime goal      | over   | 104,823 | -23.1% ± 0.7 | -25.8% (66,973)    | -26.3% (14,122)      | -13.6% (23,728)   |
| Anytime goal      | under  | 81,095  | -4.5% ± 0.1  | -4.5% (66,973)     | -4.5% (14,122)       | –                 |

## 3. Does the model know something the line doesn't?

Log loss, lower is better. **w** = weight the line-anchored blend puts on the model (0 = ignore it).

| Market                      | Props   | Line   | Model   | Blend   | Blend vs. line (z)   | w    | Shift   |
|:----------------------------|:--------|:-------|:--------|:--------|:---------------------|:-----|:--------|
| Shots on goal               | 16,892  | 0.6828 | 0.6840  | 0.6827  | +0.3                 | 0.27 | -0.04   |
| Blocked shots               | 10,417  | 0.6847 | 0.6811  | 0.6802  | +5.5                 | 0.49 | -0.05   |
| Goalie saves                | 4,905   | 0.6924 | 0.6867  | 0.6863  | +3.7                 | 0.63 | -0.08   |
| Assists                     | 48,542  | 0.6153 | 0.6158  | 0.6142  | +4.1                 | 0.30 | -0.06   |
| Points                      | 47,959  | 0.6677 | 0.6699  | 0.6676  | +0.5                 | 0.21 | -0.02   |
| Power-play points           | 24,656  | 0.5248 | 0.5320  | 0.5238  | +1.8                 | 0.09 | -0.10   |
| Power-play points (one-way) | 3,391   | 0.5519 | 0.5523  | 0.5428  | +3.7                 | 0.14 | -0.17   |
| Anytime goal                | 78,412  | 0.3936 | 0.3911  | 0.3904  | +11.3                | 0.55 | -0.08   |
| Anytime goal (one-way)      | 22,079  | 0.4001 | 0.3996  | 0.3981  | +4.5                 | 0.28 | -0.13   |

*One-way* = DraftKings lists no under, so the *Line* column still includes the book's cut.

## 4. Every rule

| Market            | Side   | Rule   | Verdict      | Bets   | ROI           | z    | ESPN BET 2024-25   | ESPN BET fall 2025   | DraftKings 2026   |
|:------------------|:-------|:-------|:-------------|:-------|:--------------|:-----|:-------------------|:---------------------|:------------------|
| Shots on goal     | under  | EV3    | no edge      | 1,501  | -3.2% ± 2.7   | -1.2 | +1.2% (59)         | -5.4% (1,380)        | +40.2% (62)       |
| Shots on goal     | under  | EV5    | too few bets | 600    | -3.0% ± 4.5   | -0.7 | -15.3% (30)        | -4.4% (555)          | +72.5% (15)       |
| Shots on goal     | under  | EV8    | too few bets | 44     | +11.7% ± 18.6 | 0.6  | -100.0% (6)        | +28.3% (35)          | +41.7% (3)        |
| Shots on goal     | under  | PURE10 | no edge      | 1,380  | +4.1% ± 2.6   | 1.5  | -31.4% (15)        | -2.2% (340)          | +6.7% (1,025)     |
| Shots on goal     | over   | PURE10 | no edge      | 154    | +6.2% ± 8.5   | 0.7  | +12.2% (7)         | +5.7% (53)           | +6.1% (94)        |
| Blocked shots     | under  | EV3    | PROVEN       | 2,773  | +6.7% ± 2.1   | 3.2  | +7.7% (1,934)      | +4.4% (376)          | +4.3% (463)       |
| Blocked shots     | under  | EV5    | PROVEN       | 1,285  | +11.1% ± 3.1  | 3.6  | +13.6% (850)       | -0.7% (140)          | +9.6% (295)       |
| Blocked shots     | under  | EV8    | no edge      | 388    | +7.2% ± 5.9   | 1.2  | +1.2% (226)        | +3.0% (32)           | +18.6% (130)      |
| Blocked shots     | under  | EV12   | too few bets | 102    | -4.0% ± 11.3  | -0.4 | -18.7% (50)        | +125.0% (1)          | +7.9% (51)        |
| Blocked shots     | under  | PURE10 | PROVEN       | 2,468  | +7.3% ± 2.2   | 3.3  | +7.9% (1,923)      | +1.4% (187)          | +6.9% (358)       |
| Goalie saves      | under  | EV3    | PROVEN       | 1,813  | +9.2% ± 2.1   | 4.4  | +11.4% (1,362)     | +16.3% (25)          | +1.9% (426)       |
| Goalie saves      | under  | EV5    | PROVEN       | 1,438  | +12.4% ± 2.4  | 5.2  | +13.4% (1,115)     | -10.7% (11)          | +9.4% (312)       |
| Goalie saves      | under  | EV8    | PROVEN       | 946    | +13.4% ± 2.9  | 4.6  | +16.1% (754)       | -33.3% (3)           | +3.6% (189)       |
| Goalie saves      | under  | EV12   | no edge      | 466    | +12.8% ± 4.2  | 3.0  | +16.6% (369)       | –                    | -1.7% (97)        |
| Goalie saves      | under  | PURE10 | PROVEN       | 839    | +13.1% ± 3.1  | 4.2  | +15.9% (665)       | -100.0% (2)          | +3.5% (172)       |
| Goalie saves      | over   | EV3    | too few bets | 74     | -10.8% ± 11.0 | -1.0 | -8.7% (31)         | -9.0% (29)           | -19.4% (14)       |
| Goalie saves      | over   | EV5    | too few bets | 35     | -30.8% ± 15.2 | -2.0 | -6.2% (14)         | -43.6% (13)          | -52.8% (8)        |
| Goalie saves      | over   | PURE10 | too few bets | 224    | +4.7% ± 6.2   | 0.8  | +13.8% (98)        | -2.9% (98)           | -0.5% (28)        |
| Assists           | under  | EV3    | PROMISING    | 447    | +7.2% ± 4.6   | 1.5  | +5.5% (291)        | -10.7% (32)          | +15.7% (124)      |
| Assists           | under  | EV5    | too few bets | 137    | +10.7% ± 9.2  | 1.2  | +6.7% (90)         | -100.0% (2)          | +23.6% (45)       |
| Assists           | under  | PURE10 | PROVEN       | 916    | +7.6% ± 2.9   | 2.6  | +7.4% (425)        | -6.1% (115)          | +12.0% (376)      |
| Assists           | over   | PURE10 | no edge      | 977    | -1.2% ± 5.0   | -0.2 | -5.5% (442)        | +6.8% (93)           | +1.5% (442)       |
| Points            | under  | EV3    | too few bets | 268    | +9.3% ± 6.2   | 1.5  | +7.0% (250)        | +2.1% (8)            | +71.9% (10)       |
| Points            | under  | EV5    | too few bets | 67     | -9.4% ± 13.0  | -0.7 | -21.9% (59)        | +66.5% (2)           | +88.4% (6)        |
| Points            | under  | PURE10 | no edge      | 1,572  | +0.9% ± 2.6   | 0.3  | +2.7% (687)        | -0.6% (303)          | -0.5% (582)       |
| Points            | over   | PURE10 | no edge      | 874    | -5.0% ± 4.4   | -1.1 | -5.9% (357)        | +7.6% (110)          | -7.6% (407)       |
| Power-play points | under  | PURE10 | too few bets | 391    | -1.8% ± 3.1   | -0.6 | +1.8% (223)        | -8.1% (148)          | +4.3% (20)        |
| Power-play points | over   | PURE10 | no edge      | 2,180  | -8.2% ± 4.0   | -2.0 | -6.5% (1,545)      | +1.6% (262)          | -21.9% (373)      |
| Anytime goal      | under  | EV3    | too few bets | 312    | -2.2% ± 4.4   | -0.5 | -2.3% (278)        | -1.1% (34)           | –                 |
| Anytime goal      | under  | EV5    | too few bets | 82     | +5.1% ± 8.6   | 0.6  | +0.1% (75)         | +58.2% (7)           | –                 |
| Anytime goal      | over   | EV3    | too few bets | 192    | -19.9% ± 17.7 | -1.1 | -10.9% (135)       | -81.7% (30)          | +3.7% (27)        |
| Anytime goal      | over   | EV5    | too few bets | 105    | +4.5% ± 28.0  | 0.2  | +13.9% (74)        | -57.7% (13)          | +11.1% (18)       |
| Anytime goal      | over   | EV8    | too few bets | 32     | +1.9% ± 40.2  | 0.0  | +25.4% (26)        | -100.0% (3)          | -100.0% (3)       |
| Anytime goal      | over   | PURE10 | no edge      | 3,413  | -3.1% ± 4.8   | -0.6 | -2.9% (849)        | +3.1% (285)          | -4.0% (2,279)     |

## 5. Fewer, better bets

Every market pooled, one bet per player, anchored EV ≥ 3%, keeping only the top N each night.

| Per night   | Bets   | Avg / night   | ROI         | z   | ESPN BET 2024-25   | ESPN BET fall 2025   | DraftKings 2026   |
|:------------|:-------|:--------------|:------------|:----|:-------------------|:---------------------|:------------------|
| Top 3       | 1,414  | 2.9           | +8.2% ± 3.1 | 2.6 | +6.2% (902)        | +1.6% (159)          | +16.3% (353)      |
| Top 5       | 2,218  | 4.5           | +7.7% ± 2.5 | 3.1 | +8.0% (1,413)      | +1.1% (261)          | +10.3% (544)      |
| Top 8       | 3,198  | 6.5           | +6.8% ± 2.0 | 3.3 | +7.7% (2,064)      | -2.3% (401)          | +9.0% (733)       |
| Top 12      | 4,171  | 8.4           | +6.3% ± 1.7 | 3.6 | +7.5% (2,721)      | -0.8% (559)          | +7.3% (891)       |
| Top 20      | 5,347  | 10.8          | +5.9% ± 1.5 | 3.9 | +8.5% (3,495)      | -3.8% (799)          | +4.7% (1,053)     |
| All         | 7,151  | 14.4          | +4.2% ± 1.3 | 3.2 | +7.7% (4,188)      | -4.6% (1,847)        | +5.7% (1,116)     |

**ROI by size of edge** (does a bigger edge really pay more?)

| Anchored EV   | Side   | Bets   | ROI           |
|:--------------|:-------|:-------|:--------------|
| 0–3%          | under  | 12,007 | -0.3% ± 0.9   |
| 0–3%          | over   | 587    | -1.2% ± 8.9   |
| 3–5%          | under  | 3,518  | +1.2% ± 1.7   |
| 3–5%          | over   | 139    | -34.4% ± 13.1 |
| 5–8%          | under  | 2,187  | +6.7% ± 2.2   |
| 5–8%          | over   | 115    | +0.5% ± 25.7  |
| 8–12%         | under  | 842    | +12.7% ± 3.5  |
| 8–12%         | over   | 31     | +12.2% ± 40.3 |
| 12–40%        | under  | 580    | +10.5% ± 4.1  |
| 12–40%        | over   | 15     | -27.3% ± 39.5 |

## 6. Data health

| Check                                | Result   |
|:-------------------------------------|:---------|
| ESPN games with props                | 3,005    |
| Matched to a box score               | 100.0%   |
| Player didn't play / no match (void) | 0.9%     |
| Two lines for one player (dropped)   | 0.7%     |
| Impossible price (dropped)           | 0.0%     |

**In-game price check.** Prices stamped after puck drop should predict results no better than earlier ones. A slope well above 1 means in-game odds leaked in, so don't trust that row.

| Era                | Market            | Props   | Games   | Stamped after puck drop   | Slope before   | Slope after   |
|:-------------------|:------------------|:--------|:--------|:--------------------------|:---------------|:--------------|
| ESPN BET 2024-25   | Shots on goal     | 854     | 49      | 100%                      | –              | 0.71 ± 0.27   |
| ESPN BET 2024-25   | Blocked shots     | 8,263   | 1,892   | 69%                       | 1.08 ± 0.14    | 1.02 ± 0.10   |
| ESPN BET 2024-25   | Goalie saves      | 3,757   | 1,921   | 74%                       | 1.09 ± 0.94    | 1.69 ± 0.52   |
| ESPN BET 2024-25   | Assists           | 29,609  | 1,922   | 68%                       | 1.17 ± 0.06    | 1.03 ± 0.04   |
| ESPN BET 2024-25   | Points            | 29,200  | 1,922   | 63%                       | 1.14 ± 0.06    | 1.06 ± 0.04   |
| ESPN BET 2024-25   | Power-play points | 19,899  | 1,922   | 65%                       | 1.00 ± 0.07    | 0.88 ± 0.06   |
| ESPN BET 2024-25   | Anytime goal      | 66,973  | 1,922   | 68%                       | 1.23 ± 0.03 ⚠  | 1.23 ± 0.02 ⚠ |
| ESPN BET fall 2025 | Shots on goal     | 5,358   | 410     | 99%                       | –              | 1.12 ± 0.10   |
| ESPN BET fall 2025 | Blocked shots     | 1,817   | 409     | 99%                       | –              | 1.35 ± 0.19   |
| ESPN BET fall 2025 | Goalie saves      | 759     | 402     | 100%                      | –              | -1.07 ± 0.90  |
| ESPN BET fall 2025 | Assists           | 6,558   | 410     | 99%                       | –              | 1.05 ± 0.07   |
| ESPN BET fall 2025 | Points            | 6,414   | 410     | 99%                       | –              | 1.15 ± 0.07   |
| ESPN BET fall 2025 | Power-play points | 4,455   | 410     | 99%                       | –              | 0.88 ± 0.10   |
| ESPN BET fall 2025 | Anytime goal      | 14,122  | 410     | 99%                       | 1.87 ± 0.44    | 1.26 ± 0.04 ⚠ |
| DraftKings 2026    | Shots on goal     | 11,414  | 672     | 30%                       | 0.94 ± 0.09    | 1.13 ± 0.12   |
| DraftKings 2026    | Blocked shots     | 1,445   | 420     | 34%                       | 0.84 ± 0.23    | 1.48 ± 0.32   |
| DraftKings 2026    | Goalie saves      | 1,313   | 670     | 51%                       | 1.22 ± 1.09    | 1.36 ± 0.96   |
| DraftKings 2026    | Assists           | 13,512  | 672     | 27%                       | 1.17 ± 0.05    | 1.25 ± 0.08   |
| DraftKings 2026    | Points            | 13,482  | 672     | 28%                       | 1.08 ± 0.05    | 1.10 ± 0.08   |
| DraftKings 2026    | Power-play points | 6,729   | 646     | 32%                       | 1.04 ± 0.09    | 1.20 ± 0.14   |
| DraftKings 2026    | Anytime goal      | 23,728  | 672     | 36%                       | 1.00 ± 0.03    | 0.98 ± 0.05   |

## 7. Projection accuracy

| Market            | Season   | Model error   | Player-average error   | Bias   |
|:------------------|:---------|:--------------|:-----------------------|:-------|
| Shots on goal     | 2024     | 1.052         | 1.067                  | +0.9%  |
| Shots on goal     | 2025     | 1.018         | 1.040                  | -1.3%  |
| Shots on goal     | 2026     | 1.011         | 1.027                  | -1.0%  |
| Shots on goal     | 2027     | 0.995         | 1.013                  | -1.2%  |
| Blocked shots     | 2024     | 0.758         | 0.754                  | +0.5%  |
| Blocked shots     | 2025     | 0.753         | 0.754                  | +1.4%  |
| Blocked shots     | 2026     | 0.724         | 0.730                  | +2.1%  |
| Blocked shots     | 2027     | 0.709         | 0.715                  | +2.4%  |
| Assists           | 2024     | 0.400         | 0.413                  | +1.6%  |
| Assists           | 2025     | 0.396         | 0.409                  | +0.4%  |
| Assists           | 2026     | 0.401         | 0.413                  | +0.1%  |
| Assists           | 2027     | 0.403         | 0.414                  | -0.4%  |
| Points            | 2024     | 0.525         | 0.542                  | +1.4%  |
| Points            | 2025     | 0.518         | 0.535                  | +0.3%  |
| Points            | 2026     | 0.525         | 0.540                  | +0.0%  |
| Points            | 2027     | 0.530         | 0.543                  | -0.6%  |
| Anytime goal      | 2024     | 0.269         | 0.276                  | +1.4%  |
| Anytime goal      | 2025     | 0.264         | 0.272                  | +0.4%  |
| Anytime goal      | 2026     | 0.269         | 0.276                  | -0.1%  |
| Anytime goal      | 2027     | 0.274         | 0.280                  | -0.6%  |
| Power-play points | 2024     | 0.162         | 0.173                  | +2.9%  |
| Power-play points | 2025     | 0.155         | 0.167                  | +1.2%  |
| Power-play points | 2026     | 0.158         | 0.169                  | +1.3%  |
| Power-play points | 2027     | 0.166         | 0.175                  | +1.3%  |
| Goalie saves      | 2024     | 5.588         | 5.991                  | +1.4%  |
| Goalie saves      | 2025     | 5.334         | 5.907                  | +0.4%  |
| Goalie saves      | 2026     | 5.333         | 5.936                  | +0.7%  |
| Goalie saves      | 2027     | 5.155         | 5.619                  | +0.1%  |
