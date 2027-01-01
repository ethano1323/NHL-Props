# NHL props backtest: **PASS**

Prices: Feb 20, 2024 to Dec 31, 2026 · 3,069 games · 276,631 graded props · every bet 1u at ESPN's last price, one sportsbook.

**PROVEN** = profitable at ESPN BET *and* DraftKings, 300+ bets, z ≥ 2.5. **PROMISING** = profitable at both, z ≥ 1.5. 34 rules were tested, so luck alone would produce about 0.2 with z ≥ 2.5 if the true ROI were zero.

## 1. Rules that passed

| Market        | Side   | Rule   | Verdict   | Bets   | Win %   | ROI          | z   | ESPN BET 2024-25   | ESPN BET fall 2025   | DraftKings 2026   |
|:--------------|:-------|:-------|:----------|:-------|:--------|:-------------|:----|:-------------------|:---------------------|:------------------|
| Goalie saves  | under  | EV5    | PROVEN    | 1,454  | 59.8%   | +12.3% ± 2.4 | 5.2 | +13.3% (1,124)     | -10.7% (11)          | +9.3% (319)       |
| Goalie saves  | under  | EV8    | PROVEN    | 955    | 60.7%   | +14.1% ± 2.9 | 4.9 | +16.8% (762)       | -33.3% (3)           | +4.0% (190)       |
| Goalie saves  | under  | PURE10 | PROVEN    | 840    | 60.7%   | +13.8% ± 3.1 | 4.5 | +16.8% (663)       | -100.0% (2)          | +3.8% (175)       |
| Goalie saves  | under  | EV3    | PROVEN    | 1,835  | 58.3%   | +9.3% ± 2.1  | 4.4 | +11.4% (1,368)     | +21.8% (27)          | +2.0% (440)       |
| Blocked shots | under  | EV5    | PROVEN    | 1,301  | 53.0%   | +11.1% ± 3.1 | 3.6 | +13.6% (857)       | -0.8% (138)          | +9.4% (306)       |
| Goalie saves  | under  | EV12   | PROVEN    | 470    | 60.9%   | +14.2% ± 4.2 | 3.4 | +17.7% (372)       | –                    | +0.9% (98)        |
| Blocked shots | under  | EV3    | PROVEN    | 2,798  | 51.5%   | +6.8% ± 2.1  | 3.3 | +7.9% (1,937)      | +5.2% (371)          | +3.6% (490)       |
| Blocked shots | under  | PURE10 | PROVEN    | 2,481  | 52.1%   | +7.0% ± 2.2  | 3.2 | +7.9% (1,919)      | +1.5% (183)          | +5.0% (379)       |
| Assists       | under  | PURE10 | PROMISING | 936    | 62.5%   | +6.6% ± 2.9  | 2.3 | +7.5% (422)        | -7.9% (112)          | +9.7% (402)       |
| Assists       | under  | EV3    | PROMISING | 456    | 57.7%   | +6.9% ± 4.6  | 1.5 | +5.1% (292)        | -10.7% (32)          | +15.2% (132)      |

## 2. Betting every line blind (no model)

| Market            | Side   | Bets    | ROI          | ESPN BET 2024-25   | ESPN BET fall 2025   | DraftKings 2026   |
|:------------------|:-------|:--------|:-------------|:-------------------|:---------------------|:------------------|
| Shots on goal     | over   | 18,676  | -8.7% ± 0.7  | -18.1% (854)       | -5.7% (5,358)        | -9.4% (12,464)    |
| Shots on goal     | under  | 18,676  | -4.2% ± 0.7  | +6.8% (854)        | -5.6% (5,358)        | -4.3% (12,464)    |
| Blocked shots     | over   | 11,621  | -14.2% ± 0.8 | -14.4% (8,263)     | -14.1% (1,817)       | -13.1% (1,541)    |
| Blocked shots     | under  | 11,621  | +1.6% ± 0.9  | +2.4% (8,263)      | +0.6% (1,817)        | -1.2% (1,541)     |
| Goalie saves      | over   | 5,955   | -12.3% ± 1.2 | -15.6% (3,757)     | -4.7% (759)          | -7.6% (1,439)     |
| Goalie saves      | under  | 5,955   | -0.7% ± 1.2  | +2.8% (3,757)      | -7.4% (759)          | -6.4% (1,439)     |
| Assists           | over   | 51,052  | -12.2% ± 0.7 | -12.0% (29,609)    | -10.5% (6,558)       | -13.5% (14,885)   |
| Assists           | under  | 51,052  | -3.8% ± 0.4  | -3.6% (29,609)     | -4.9% (6,558)        | -3.7% (14,885)    |
| Points            | over   | 50,470  | -7.9% ± 0.6  | -7.9% (29,200)     | -5.3% (6,414)        | -9.3% (14,856)    |
| Points            | under  | 50,470  | -5.3% ± 0.6  | -5.1% (29,200)     | -6.5% (6,414)        | -5.4% (14,856)    |
| Power-play points | over   | 31,724  | -14.9% ± 1.4 | -13.0% (19,899)    | -16.4% (4,455)       | -18.8% (7,370)    |
| Power-play points | under  | 25,590  | -3.5% ± 0.5  | -3.8% (19,899)     | -2.5% (4,455)        | -2.5% (1,236)     |
| Anytime goal      | over   | 107,133 | -22.9% ± 0.7 | -25.8% (66,973)    | -26.3% (14,122)      | -13.4% (26,038)   |
| Anytime goal      | under  | 81,095  | -4.5% ± 0.1  | -4.5% (66,973)     | -4.5% (14,122)       | –                 |

## 3. Does the model know something the line doesn't?

Log loss, lower is better. **w** = weight the line-anchored blend puts on the model (0 = ignore it).

| Market                      | Props   | Line   | Model   | Blend   | Blend vs. line (z)   | w    | Shift   |
|:----------------------------|:--------|:-------|:--------|:--------|:---------------------|:-----|:--------|
| Shots on goal               | 17,942  | 0.6828 | 0.6839  | 0.6827  | +0.3                 | 0.27 | -0.04   |
| Blocked shots               | 10,513  | 0.6846 | 0.6810  | 0.6800  | +5.5                 | 0.49 | -0.05   |
| Goalie saves                | 5,031   | 0.6923 | 0.6867  | 0.6863  | +3.7                 | 0.63 | -0.08   |
| Assists                     | 49,915  | 0.6150 | 0.6154  | 0.6138  | +4.2                 | 0.30 | -0.06   |
| Points                      | 49,333  | 0.6672 | 0.6693  | 0.6670  | +0.7                 | 0.21 | -0.02   |
| Power-play points           | 24,656  | 0.5248 | 0.5319  | 0.5238  | +1.8                 | 0.09 | -0.10   |
| Power-play points (one-way) | 4,032   | 0.5497 | 0.5481  | 0.5398  | +4.2                 | 0.14 | -0.17   |
| Anytime goal                | 78,412  | 0.3936 | 0.3911  | 0.3904  | +11.3                | 0.55 | -0.08   |
| Anytime goal (one-way)      | 24,389  | 0.4005 | 0.3999  | 0.3985  | +4.8                 | 0.28 | -0.13   |

*One-way* = DraftKings lists no under, so the *Line* column still includes the book's cut.

## 4. Every rule

| Market            | Side   | Rule   | Verdict      | Bets   | ROI           | z    | ESPN BET 2024-25   | ESPN BET fall 2025   | DraftKings 2026   |
|:------------------|:-------|:-------|:-------------|:-------|:--------------|:-----|:-------------------|:---------------------|:------------------|
| Shots on goal     | under  | EV3    | no edge      | 1,510  | -3.4% ± 2.7   | -1.3 | +1.2% (59)         | -5.7% (1,386)        | +39.8% (65)       |
| Shots on goal     | under  | EV5    | too few bets | 601    | -2.6% ± 4.5   | -0.6 | -15.3% (30)        | -4.2% (554)          | +73.2% (17)       |
| Shots on goal     | under  | EV8    | too few bets | 45     | +13.8% ± 18.0 | 0.8  | -100.0% (6)        | +30.4% (36)          | +41.7% (3)        |
| Shots on goal     | under  | PURE10 | no edge      | 1,426  | +3.8% ± 2.6   | 1.5  | -26.6% (14)        | -2.4% (340)          | +6.1% (1,072)     |
| Shots on goal     | over   | PURE10 | no edge      | 162    | +0.7% ± 8.3   | 0.1  | +12.2% (7)         | +5.7% (53)           | -2.6% (102)       |
| Blocked shots     | under  | EV3    | PROVEN       | 2,798  | +6.8% ± 2.1   | 3.3  | +7.9% (1,937)      | +5.2% (371)          | +3.6% (490)       |
| Blocked shots     | under  | EV5    | PROVEN       | 1,301  | +11.1% ± 3.1  | 3.6  | +13.6% (857)       | -0.8% (138)          | +9.4% (306)       |
| Blocked shots     | under  | EV8    | no edge      | 395    | +7.2% ± 5.9   | 1.2  | +0.7% (227)        | +3.0% (32)           | +19.1% (136)      |
| Blocked shots     | under  | EV12   | too few bets | 104    | -1.7% ± 11.2  | -0.2 | -18.7% (50)        | +125.0% (1)          | +11.9% (53)       |
| Blocked shots     | under  | PURE10 | PROVEN       | 2,481  | +7.0% ± 2.2   | 3.2  | +7.9% (1,919)      | +1.5% (183)          | +5.0% (379)       |
| Goalie saves      | under  | EV3    | PROVEN       | 1,835  | +9.3% ± 2.1   | 4.4  | +11.4% (1,368)     | +21.8% (27)          | +2.0% (440)       |
| Goalie saves      | under  | EV5    | PROVEN       | 1,454  | +12.3% ± 2.4  | 5.2  | +13.3% (1,124)     | -10.7% (11)          | +9.3% (319)       |
| Goalie saves      | under  | EV8    | PROVEN       | 955    | +14.1% ± 2.9  | 4.9  | +16.8% (762)       | -33.3% (3)           | +4.0% (190)       |
| Goalie saves      | under  | EV12   | PROVEN       | 470    | +14.2% ± 4.2  | 3.4  | +17.7% (372)       | –                    | +0.9% (98)        |
| Goalie saves      | under  | PURE10 | PROVEN       | 840    | +13.8% ± 3.1  | 4.5  | +16.8% (663)       | -100.0% (2)          | +3.8% (175)       |
| Goalie saves      | over   | EV3    | too few bets | 71     | -17.8% ± 11.1 | -1.6 | -15.9% (29)        | -16.1% (27)          | -24.8% (15)       |
| Goalie saves      | over   | EV5    | too few bets | 32     | -36.1% ± 15.6 | -2.3 | -6.5% (12)         | -54.5% (12)          | -52.8% (8)        |
| Goalie saves      | over   | PURE10 | too few bets | 230    | +6.0% ± 6.1   | 1.0  | +11.6% (98)        | -0.9% (100)          | +10.2% (32)       |
| Assists           | under  | EV3    | PROMISING    | 456    | +6.9% ± 4.6   | 1.5  | +5.1% (292)        | -10.7% (32)          | +15.2% (132)      |
| Assists           | under  | EV5    | too few bets | 137    | +11.3% ± 9.1  | 1.2  | +6.5% (88)         | -100.0% (2)          | +25.1% (47)       |
| Assists           | under  | PURE10 | PROMISING    | 936    | +6.6% ± 2.9   | 2.3  | +7.5% (422)        | -7.9% (112)          | +9.7% (402)       |
| Assists           | over   | PURE10 | no edge      | 1,001  | -2.0% ± 5.0   | -0.4 | -7.5% (442)        | +6.8% (93)           | +1.4% (466)       |
| Points            | under  | EV3    | too few bets | 283    | +10.0% ± 6.0  | 1.7  | +8.3% (264)        | +2.1% (8)            | +56.3% (11)       |
| Points            | under  | EV5    | too few bets | 77     | +0.2% ± 12.3  | 0.0  | -9.4% (69)         | +66.5% (2)           | +88.4% (6)        |
| Points            | under  | PURE10 | no edge      | 1,622  | -0.2% ± 2.6   | -0.1 | +1.5% (680)        | -1.6% (301)          | -1.4% (641)       |
| Points            | over   | PURE10 | no edge      | 911    | -6.2% ± 4.3   | -1.4 | -5.0% (365)        | +6.1% (109)          | -10.3% (437)      |
| Power-play points | under  | PURE10 | too few bets | 394    | -2.6% ± 3.1   | -0.8 | +0.1% (224)        | -7.6% (150)          | +4.3% (20)        |
| Power-play points | over   | PURE10 | no edge      | 2,201  | -7.6% ± 4.0   | -1.9 | -5.4% (1,541)      | +1.6% (262)          | -22.3% (398)      |
| Anytime goal      | under  | EV3    | too few bets | 311    | -2.9% ± 4.4   | -0.7 | -3.1% (277)        | -1.1% (34)           | –                 |
| Anytime goal      | under  | EV5    | too few bets | 82     | +5.1% ± 8.6   | 0.6  | +0.1% (75)         | +58.2% (7)           | –                 |
| Anytime goal      | over   | EV3    | too few bets | 200    | -23.1% ± 17.1 | -1.4 | -12.9% (138)       | -81.0% (29)          | -15.2% (33)       |
| Anytime goal      | over   | EV5    | too few bets | 107    | +8.6% ± 28.0  | 0.3  | +19.4% (76)        | -57.7% (13)          | +11.1% (18)       |
| Anytime goal      | over   | EV8    | too few bets | 34     | -4.1% ± 38.2  | -0.1 | +20.7% (27)        | -100.0% (3)          | -100.0% (4)       |
| Anytime goal      | over   | PURE10 | no edge      | 3,662  | -4.8% ± 4.7   | -1.0 | -3.6% (860)        | +3.1% (285)          | -6.1% (2,517)     |

## 5. Fewer, better bets

Every market pooled, one bet per player, anchored EV ≥ 3%, keeping only the top N each night.

| Per night   | Bets   | Avg / night   | ROI         | z   | ESPN BET 2024-25   | ESPN BET fall 2025   | DraftKings 2026   |
|:------------|:-------|:--------------|:------------|:----|:-------------------|:---------------------|:------------------|
| Top 3       | 1,440  | 2.9           | +6.6% ± 2.9 | 2.3 | +6.9% (903)        | +1.6% (159)          | +8.1% (378)       |
| Top 5       | 2,266  | 4.5           | +7.1% ± 2.5 | 2.9 | +7.5% (1,422)      | +1.6% (262)          | +8.5% (582)       |
| Top 8       | 3,254  | 6.5           | +6.3% ± 2.0 | 3.1 | +7.6% (2,071)      | -2.1% (402)          | +7.1% (781)       |
| Top 12      | 4,230  | 8.4           | +6.0% ± 1.7 | 3.5 | +7.4% (2,730)      | -0.2% (558)          | +5.6% (942)       |
| Top 20      | 5,415  | 10.8          | +5.7% ± 1.5 | 3.8 | +8.4% (3,509)      | -3.0% (797)          | +3.6% (1,109)     |
| All         | 7,231  | 14.4          | +4.1% ± 1.3 | 3.1 | +7.7% (4,209)      | -4.6% (1,847)        | +4.8% (1,175)     |

**ROI by size of edge** (does a bigger edge really pay more?)

| Anchored EV   | Side   | Bets   | ROI           |
|:--------------|:-------|:-------|:--------------|
| 0–3%          | under  | 12,163 | -0.2% ± 0.9   |
| 0–3%          | over   | 590    | -1.3% ± 8.8   |
| 3–5%          | under  | 3,554  | +1.0% ± 1.7   |
| 3–5%          | over   | 146    | -44.6% ± 11.7 |
| 5–8%          | under  | 2,213  | +6.7% ± 2.2   |
| 5–8%          | over   | 112    | +5.6% ± 26.8  |
| 8–12%         | under  | 853    | +12.8% ± 3.4  |
| 8–12%         | over   | 33     | +5.4% ± 38.3  |
| 12–40%        | under  | 586    | +12.0% ± 4.1  |
| 12–40%        | over   | 15     | -27.3% ± 39.5 |

## 6. Data health

| Check                                | Result   |
|:-------------------------------------|:---------|
| ESPN games with props                | 3,070    |
| Matched to a box score               | 100.0%   |
| Player didn't play / no match (void) | 0.9%     |
| Two lines for one player (dropped)   | 0.6%     |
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
| DraftKings 2026    | Shots on goal     | 12,464  | 737     | 29%                       | 0.95 ± 0.08    | 1.14 ± 0.12   |
| DraftKings 2026    | Blocked shots     | 1,541   | 457     | 34%                       | 0.89 ± 0.23    | 1.52 ± 0.32   |
| DraftKings 2026    | Goalie saves      | 1,439   | 734     | 50%                       | 1.42 ± 1.05    | 1.51 ± 0.93   |
| DraftKings 2026    | Assists           | 14,885  | 737     | 27%                       | 1.16 ± 0.05    | 1.21 ± 0.08   |
| DraftKings 2026    | Points            | 14,856  | 737     | 27%                       | 1.11 ± 0.05    | 1.08 ± 0.07   |
| DraftKings 2026    | Power-play points | 7,370   | 711     | 32%                       | 1.04 ± 0.09    | 1.22 ± 0.14   |
| DraftKings 2026    | Anytime goal      | 26,038  | 737     | 36%                       | 1.00 ± 0.03    | 0.99 ± 0.04   |

## 7. Projection accuracy

| Market            | Season   | Model error   | Player-average error   | Bias   |
|:------------------|:---------|:--------------|:-----------------------|:-------|
| Shots on goal     | 2024     | 1.052         | 1.067                  | +1.0%  |
| Shots on goal     | 2025     | 1.018         | 1.040                  | -1.3%  |
| Shots on goal     | 2026     | 1.011         | 1.027                  | -1.0%  |
| Shots on goal     | 2027     | 0.995         | 1.012                  | -1.2%  |
| Blocked shots     | 2024     | 0.759         | 0.754                  | +0.5%  |
| Blocked shots     | 2025     | 0.754         | 0.753                  | +1.4%  |
| Blocked shots     | 2026     | 0.724         | 0.730                  | +2.1%  |
| Blocked shots     | 2027     | 0.709         | 0.716                  | +2.3%  |
| Assists           | 2024     | 0.401         | 0.413                  | +1.6%  |
| Assists           | 2025     | 0.396         | 0.409                  | +0.4%  |
| Assists           | 2026     | 0.401         | 0.413                  | +0.1%  |
| Assists           | 2027     | 0.402         | 0.413                  | -0.5%  |
| Points            | 2024     | 0.525         | 0.542                  | +1.5%  |
| Points            | 2025     | 0.518         | 0.535                  | +0.3%  |
| Points            | 2026     | 0.525         | 0.540                  | -0.0%  |
| Points            | 2027     | 0.529         | 0.541                  | -0.7%  |
| Anytime goal      | 2024     | 0.269         | 0.276                  | +1.5%  |
| Anytime goal      | 2025     | 0.264         | 0.272                  | +0.4%  |
| Anytime goal      | 2026     | 0.269         | 0.276                  | -0.1%  |
| Anytime goal      | 2027     | 0.274         | 0.280                  | -0.8%  |
| Power-play points | 2024     | 0.162         | 0.173                  | +2.9%  |
| Power-play points | 2025     | 0.155         | 0.167                  | +1.2%  |
| Power-play points | 2026     | 0.158         | 0.169                  | +1.3%  |
| Power-play points | 2027     | 0.164         | 0.174                  | +1.6%  |
| Goalie saves      | 2024     | 5.589         | 5.991                  | +1.5%  |
| Goalie saves      | 2025     | 5.333         | 5.908                  | +0.4%  |
| Goalie saves      | 2026     | 5.333         | 5.936                  | +0.6%  |
| Goalie saves      | 2027     | 5.145         | 5.599                  | +0.2%  |
