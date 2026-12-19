# Japan fare tracker

Cheapest economy fares for 1 adult: 14–18-day trips leaving **Oct 1 – Nov 15, 2027**, to Tokyo or Osaka/Kyoto. It prices round trips and one-way flights out and home, so a trip can land in one city and leave from another. Each fare is re-priced every 4 days (8 searches a day). Prices are from Google Flights (via SerpApi). Updated Sat, Dec 19, 2026.

| From | Best fare now | Route | Dates | Since last check | Lowest seen | Trend |
|---|---:|---|---|---|---:|---|
| Los Angeles (LAX) | **$827** | Tokyo round trip | Oct 3 → 19 (16 days) · priced Dec 18 | no change | $827 | `███▁▁▁▁▁▁▁▁▁▁` |
| New York JFK (JFK) | **$839** | Osaka/Kyoto round trip | Oct 3 → 19 (16 days) · priced Dec 18 | no change | $839 | `▁▁▁▁▁▁▁▁▁▁█▁▁` |
| Miami (MIA) | **$1,231** | Tokyo round trip | Oct 19 → Nov 4 (16 days) · priced Dec 18 | no change | $1,231 | `▃▃▃▃█▇▁▁` |
| Palm Beach (DJT) | **$1,388** | Tokyo round trip | Oct 25 → Nov 10 (16 days) · priced Dec 18 | no change | $1,388 | `███████▁▁` |
| Brisbane (BNE) | **$789** | Osaka/Kyoto round trip | Oct 3 → 19 (16 days) | ▼ $2 | $661 | `▁████████████▇` |

## Los Angeles (LAX)

![Cheapest fare from Los Angeles by day checked](charts/LAX-trend.svg)

![Price from Los Angeles by departure date](charts/LAX-dates.svg)

**Cheapest by route**

| Route | Best fare | Dates | Tickets |
|---|---:|---|---|
| Round trip, Tokyo | $827 | Oct 3 → 19 (16 days) | one round-trip ticket |
| Round trip, Osaka/Kyoto | $828 | Oct 3 → 19 (16 days) | one round-trip ticket |
| Into Tokyo, home from Osaka/Kyoto | $1,076 | Oct 3 → 17 (14 days) | $423 out Oct 3 + $653 home Oct 17 |
| Into Osaka/Kyoto, home from Tokyo | $906 | Oct 3 → 17 (14 days) | $423 out Oct 3 + $483 home Oct 17 |

<details>
<summary>Table view</summary>

Cheapest way to go for each departure date.

| Departs | Best fare | Back | Route |
|---|---:|---|---|
| Oct 1 | $867 | Oct 17 (16 days) | Tokyo round trip |
| Oct 2 | $867 | Oct 18 (16 days) | Tokyo round trip |
| Oct 3 | $827 | Oct 19 (16 days) | Tokyo round trip |
| Oct 4 | $827 | Oct 20 (16 days) | Tokyo round trip |
| Oct 5 | $827 | Oct 21 (16 days) | Tokyo round trip |
| Oct 6 | $868 | Oct 22 (16 days) | Osaka/Kyoto round trip |
| Oct 7 | $907 | Oct 23 (16 days) | Tokyo round trip |
| Oct 8 | $867 | Oct 24 (16 days) | Tokyo round trip |
| Oct 9 | $867 | Oct 25 (16 days) | Tokyo round trip |
| Oct 10 | $827 | Oct 26 (16 days) | Tokyo round trip |
| Oct 11 | $827 | Oct 27 (16 days) | Tokyo round trip |
| Oct 12 | $929 | Oct 28 (16 days) | Tokyo round trip |
| Oct 13 | $906 | Oct 27 (14 days) | Tokyo, two one-ways |
| Oct 14 | $973 | Oct 28 (14 days) | Tokyo, two one-ways |
| Oct 15 | $958 | Oct 29 (14 days) | Tokyo, two one-ways |
| Oct 16 | $958 | Oct 30 (14 days) | Tokyo, two one-ways |
| Oct 17 | $1,004 | Nov 4 (18 days) | Tokyo, two one-ways |
| Oct 18 | $976 | Nov 3 (16 days) | Tokyo round trip |
| Oct 19 | $976 | Nov 4 (16 days) | Tokyo round trip |
| Oct 20 | $1,026 | Nov 5 (16 days) | Tokyo round trip |
| Oct 21 | $1,067 | Nov 6 (16 days) | Tokyo round trip |
| Oct 22 | $1,067 | Nov 7 (16 days) | Tokyo round trip |
| Oct 23 | $1,026 | Nov 8 (16 days) | Tokyo round trip |
| Oct 24 | $1,026 | Nov 9 (16 days) | Tokyo round trip |
| Oct 25 | $976 | Nov 10 (16 days) | Tokyo round trip |
| Oct 26 | $1,017 | Nov 11 (16 days) | Tokyo round trip |
| Oct 27 | $1,026 | Nov 12 (16 days) | Tokyo round trip |
| Oct 28 | $1,026 | Nov 13 (16 days) | Tokyo round trip |
| Oct 29 | $1,144 | Nov 12 (14 days) | into Tokyo, home from Osaka/Kyoto |

One-way prices by flight date.

| Date | To Tokyo | To Osaka/Kyoto | Home from Tokyo | Home from Osaka/Kyoto |
|---|---:|---:|---:|---:|
| Oct 1 | $475 | $475 | — | — |
| Oct 2 | $475 | $475 | — | — |
| Oct 3 | $423 | $423 | — | — |
| Oct 4 | $423 | $423 | — | — |
| Oct 5 | $423 | $423 | — | — |
| Oct 6 | $423 | $423 | — | — |
| Oct 7 | $460 | $488 | — | — |
| Oct 8 | $475 | $475 | — | — |
| Oct 9 | $475 | $475 | — | — |
| Oct 10 | $423 | $423 | — | — |
| Oct 11 | $423 | $423 | — | — |
| Oct 12 | $490 | $488 | — | — |
| Oct 13 | $423 | $423 | — | — |
| Oct 14 | $490 | $504 | — | — |
| Oct 15 | $475 | $475 | $473 | $653 |
| Oct 16 | $475 | $475 | $483 | $653 |
| Oct 17 | $423 | $423 | $483 | $653 |
| Oct 18 | $423 | $423 | $483 | $653 |
| Oct 19 | $504 | $504 | $483 | $653 |
| Oct 20 | $504 | $504 | $483 | $653 |
| Oct 21 | $504 | $549 | $483 | $659 |
| Oct 22 | $534 | $564 | $483 | $653 |
| Oct 23 | $534 | $564 | $483 | $675 |
| Oct 24 | $534 | $564 | $483 | $653 |
| Oct 25 | $504 | $504 | $483 | $653 |
| Oct 26 | $504 | $504 | $483 | $653 |
| Oct 27 | $504 | $504 | $483 | $653 |
| Oct 28 | $534 | $504 | $483 | $653 |
| Oct 29 | $475 | $475 | $483 | $653 |
| Oct 30 | $534 | $540 | $483 | $653 |
| Oct 31 | $423 | $423 | $648 | $659 |
| Nov 1 | $423 | $423 | $613 | $653 |
| Nov 2 | $490 | $488 | $594 | $653 |
| Nov 3 | $423 | $423 | $624 | $653 |
| Nov 4 | $490 | $504 | $581 | $653 |
| Nov 5 | $475 | $475 | $641 | $669 |
| Nov 6 | $542 | $475 | $601 | $709 |
| Nov 7 | $423 | $423 | $616 | $669 |
| Nov 8 | $423 | $423 | $663 | $669 |
| Nov 9 | $490 | $488 | $624 | $669 |
| Nov 10 | $423 | $423 | $663 | $669 |
| Nov 11 | $490 | $488 | $663 | $669 |
| Nov 12 | $475 | $475 | — | $669 |
| Nov 13 | $564 | $564 | — | — |
| Nov 14 | $423 | $423 | — | — |

Best fare by day checked.

| Checked | Best fare | Route | Dates | Priced on |
|---|---:|---|---|---|
| Dec 19 | $827 | Tokyo round trip | Oct 3 → 19 (16 days) | Dec 18 |
| Dec 18 | $827 | Tokyo round trip | Oct 3 → 19 (16 days) | Dec 18 |
| Dec 13 | $827 | Tokyo round trip | Oct 6 → 20 (14 days) | Dec 10 |
| Dec 12 | $827 | Tokyo round trip | Oct 6 → 20 (14 days) | Dec 10 |
| Dec 11 | $827 | Tokyo round trip | Oct 6 → 20 (14 days) | Dec 10 |
| Dec 10 | $827 | Tokyo round trip | Oct 4 → 20 (16 days) | Dec 6 |
| Dec 9 | $827 | Tokyo round trip | Oct 4 → 20 (16 days) | Dec 6 |
| Dec 8 | $827 | Tokyo round trip | Oct 4 → 20 (16 days) | Dec 6 |
| Dec 7 | $827 | Tokyo round trip | Oct 4 → 20 (16 days) | Dec 6 |
| Dec 6 | $827 | Tokyo round trip | Oct 4 → 20 (16 days) | Dec 6 |
| Dec 5 | $829 | Osaka/Kyoto round trip | Oct 3 → 18 (15 days) | Dec 3 |
| Dec 4 | $829 | Osaka/Kyoto round trip | Oct 3 → 18 (15 days) | Dec 3 |
| Dec 3 | $829 | Osaka/Kyoto round trip | Oct 3 → 18 (15 days) | Dec 3 |

</details>

## New York JFK (JFK)

![Cheapest fare from New York JFK by day checked](charts/JFK-trend.svg)

![Price from New York JFK by departure date](charts/JFK-dates.svg)

**Cheapest by route**

| Route | Best fare | Dates | Tickets |
|---|---:|---|---|
| Round trip, Tokyo | $840 | Oct 3 → 19 (16 days) | one round-trip ticket |
| Round trip, Osaka/Kyoto | $839 | Oct 3 → 19 (16 days) | one round-trip ticket |
| Into Tokyo, home from Osaka/Kyoto | $1,133 | Oct 3 → 18 (15 days) | $471 out Oct 3 + $662 home Oct 18 |
| Into Osaka/Kyoto, home from Tokyo | — | not priced yet | |

<details>
<summary>Table view</summary>

Cheapest way to go for each departure date.

| Departs | Best fare | Back | Route |
|---|---:|---|---|
| Oct 1 | $1,128 | Oct 17 (16 days) | Osaka/Kyoto round trip |
| Oct 2 | $1,128 | Oct 18 (16 days) | Osaka/Kyoto round trip |
| Oct 3 | $839 | Oct 19 (16 days) | Osaka/Kyoto round trip |
| Oct 4 | $1,078 | Oct 20 (16 days) | Osaka/Kyoto round trip |
| Oct 5 | $839 | Oct 21 (16 days) | Osaka/Kyoto round trip |
| Oct 6 | $1,124 | Oct 22 (16 days) | Osaka/Kyoto round trip |
| Oct 7 | $1,241 | Oct 23 (16 days) | Osaka/Kyoto round trip |
| Oct 8 | $1,204 | Oct 24 (16 days) | Tokyo round trip |
| Oct 9 | $1,125 | Oct 25 (16 days) | Tokyo round trip |
| Oct 10 | $1,053 | Oct 26 (16 days) | Tokyo round trip |
| Oct 11 | $1,122 | Oct 27 (16 days) | Osaka/Kyoto round trip |
| Oct 12 | $839 | Oct 28 (16 days) | Osaka/Kyoto round trip |
| Oct 13 | $1,124 | Oct 29 (16 days) | Osaka/Kyoto round trip |
| Oct 14 | $1,241 | Oct 30 (16 days) | Osaka/Kyoto round trip |
| Oct 15 | $1,125 | Oct 31 (16 days) | Tokyo round trip |
| Oct 16 | $1,125 | Nov 1 (16 days) | Tokyo round trip |
| Oct 17 | $1,124 | Nov 2 (16 days) | Osaka/Kyoto round trip |
| Oct 18 | $1,075 | Nov 3 (16 days) | Tokyo round trip |
| Oct 19 | $840 | Nov 4 (16 days) | Tokyo round trip |
| Oct 20 | $1,198 | Nov 5 (16 days) | Osaka/Kyoto round trip |
| Oct 21 | $1,229 | Nov 6 (16 days) | Osaka/Kyoto round trip |
| Oct 22 | $1,125 | Nov 7 (16 days) | Tokyo round trip |
| Oct 23 | $1,125 | Nov 8 (16 days) | Tokyo round trip |
| Oct 24 | $1,124 | Nov 9 (16 days) | Osaka/Kyoto round trip |
| Oct 25 | $1,113 | Nov 10 (16 days) | Tokyo round trip |
| Oct 26 | $1,078 | Nov 11 (16 days) | Osaka/Kyoto round trip |
| Oct 27 | $1,124 | Nov 12 (16 days) | Osaka/Kyoto round trip |
| Oct 28 | $1,229 | Nov 13 (16 days) | Osaka/Kyoto round trip |
| Oct 29 | $1,436 | Nov 12 (14 days) | into Tokyo, home from Osaka/Kyoto |

One-way prices by flight date.

| Date | To Tokyo | Home from Tokyo | Home from Osaka/Kyoto |
|---|---:|---:|---:|
| Oct 1 | $624 | — | — |
| Oct 2 | $624 | — | — |
| Oct 3 | $471 | — | — |
| Oct 4 | $609 | — | — |
| Oct 5 | $471 | — | — |
| Oct 6 | $722 | — | — |
| Oct 7 | $735 | — | — |
| Oct 8 | $718 | — | — |
| Oct 9 | $624 | — | — |
| Oct 10 | $624 | — | — |
| Oct 11 | $609 | — | — |
| Oct 12 | $471 | — | — |
| Oct 13 | $658 | — | — |
| Oct 14 | $722 | — | — |
| Oct 15 | $669 | $791 | $755 |
| Oct 16 | $624 | $663 | $662 |
| Oct 17 | $624 | $791 | $755 |
| Oct 18 | $609 | $660 | $662 |
| Oct 19 | $471 | $660 | $662 |
| Oct 20 | $658 | $660 | $755 |
| Oct 21 | $735 | $660 | $662 |
| Oct 22 | $624 | $791 | $755 |
| Oct 23 | $624 | $703 | $662 |
| Oct 24 | $624 | $822 | $755 |
| Oct 25 | $564 | $660 | $662 |
| Oct 26 | $564 | $663 | $662 |
| Oct 27 | $609 | $791 | $755 |
| Oct 28 | $609 | $660 | $662 |
| Oct 29 | $624 | $791 | $755 |
| Oct 30 | $624 | $791 | $662 |
| Oct 31 | $471 | $791 | $755 |
| Nov 1 | $564 | $791 | $662 |
| Nov 2 | $471 | $791 | $662 |
| Nov 3 | $564 | $791 | $812 |
| Nov 4 | $564 | $660 | $662 |
| Nov 5 | $624 | $755 | $812 |
| Nov 6 | $624 | $791 | $662 |
| Nov 7 | $624 | $663 | $669 |
| Nov 8 | $564 | $660 | $662 |
| Nov 9 | $471 | $660 | $662 |
| Nov 10 | $564 | $660 | $669 |
| Nov 11 | $564 | $660 | $662 |
| Nov 12 | $624 | — | $812 |
| Nov 13 | $624 | — | — |
| Nov 14 | $471 | — | — |

Best fare by day checked.

| Checked | Best fare | Route | Dates | Priced on |
|---|---:|---|---|---|
| Dec 19 | $839 | Osaka/Kyoto round trip | Oct 3 → 19 (16 days) | Dec 18 |
| Dec 18 | $839 | Osaka/Kyoto round trip | Oct 3 → 19 (16 days) | Dec 18 |
| Dec 16 | $1,161 | into Osaka/Kyoto, home from Tokyo | Oct 3 → 18 (15 days) | Dec 12 |
| Dec 12 | $840 | Tokyo round trip | Oct 5 → 19 (14 days) | Dec 10 |
| Dec 11 | $840 | Tokyo round trip | Oct 5 → 19 (14 days) | Dec 10 |
| Dec 10 | $840 | Tokyo round trip | Oct 3 → 19 (16 days) | Dec 6 |
| Dec 9 | $840 | Tokyo round trip | Oct 3 → 19 (16 days) | Dec 6 |
| Dec 8 | $840 | Tokyo round trip | Oct 3 → 19 (16 days) | Dec 6 |
| Dec 7 | $840 | Tokyo round trip | Oct 3 → 18 (15 days) | Dec 3 |
| Dec 6 | $840 | Tokyo round trip | Oct 3 → 18 (15 days) | Dec 3 |
| Dec 5 | $840 | Tokyo round trip | Oct 3 → 18 (15 days) | Dec 3 |
| Dec 4 | $840 | Tokyo round trip | Oct 3 → 18 (15 days) | Dec 3 |
| Dec 3 | $840 | Tokyo round trip | Oct 3 → 18 (15 days) | Dec 3 |

</details>

## Miami (MIA)

![Cheapest fare from Miami by day checked](charts/MIA-trend.svg)

![Price from Miami by departure date](charts/MIA-dates.svg)

**Cheapest by route**

| Route | Best fare | Dates | Tickets |
|---|---:|---|---|
| Round trip, Tokyo | $1,231 | Oct 19 → Nov 4 (16 days) | one round-trip ticket |
| Round trip, Osaka/Kyoto | $1,261 | Oct 3 → 19 (16 days) | one round-trip ticket |
| Into Tokyo, home from Osaka/Kyoto | $1,463 | Oct 22 → Nov 9 (18 days) | $589 out Oct 22 + $874 home Nov 9 |
| Into Osaka/Kyoto, home from Tokyo | — | not priced yet | |

<details>
<summary>Table view</summary>

Cheapest way to go for each departure date.

| Departs | Best fare | Back | Route |
|---|---:|---|---|
| Oct 1 | $1,341 | Oct 17 (16 days) | Osaka/Kyoto round trip |
| Oct 2 | $1,486 | Oct 18 (16 days) | Tokyo round trip |
| Oct 3 | $1,261 | Oct 19 (16 days) | Osaka/Kyoto round trip |
| Oct 4 | $1,380 | Oct 20 (16 days) | Tokyo round trip |
| Oct 5 | $1,261 | Oct 21 (16 days) | Osaka/Kyoto round trip |
| Oct 6 | $1,261 | Oct 22 (16 days) | Osaka/Kyoto round trip |
| Oct 7 | $1,441 | Oct 23 (16 days) | Tokyo round trip |
| Oct 8 | $1,341 | Oct 24 (16 days) | Osaka/Kyoto round trip |
| Oct 9 | $1,502 | Oct 25 (16 days) | Tokyo round trip |
| Oct 10 | $1,261 | Oct 26 (16 days) | Osaka/Kyoto round trip |
| Oct 11 | $1,381 | Oct 27 (16 days) | Tokyo round trip |
| Oct 12 | $1,261 | Oct 28 (16 days) | Osaka/Kyoto round trip |
| Oct 13 | $1,261 | Oct 29 (16 days) | Osaka/Kyoto round trip |
| Oct 14 | $1,377 | Oct 30 (16 days) | Tokyo round trip |
| Oct 15 | $1,341 | Oct 31 (16 days) | Osaka/Kyoto round trip |
| Oct 16 | $1,375 | Nov 1 (16 days) | Osaka/Kyoto round trip |
| Oct 17 | $1,261 | Nov 2 (16 days) | Osaka/Kyoto round trip |
| Oct 18 | $1,380 | Nov 3 (16 days) | Tokyo round trip |
| Oct 19 | $1,231 | Nov 4 (16 days) | Tokyo round trip |
| Oct 20 | $1,231 | Nov 5 (16 days) | Tokyo round trip |
| Oct 21 | $1,461 | Nov 6 (16 days) | Tokyo round trip |
| Oct 22 | $1,231 | Nov 7 (16 days) | Tokyo round trip |
| Oct 23 | $1,231 | Nov 8 (16 days) | Tokyo round trip |
| Oct 24 | $1,261 | Nov 9 (16 days) | Osaka/Kyoto round trip |
| Oct 25 | $1,231 | Nov 10 (16 days) | Tokyo round trip |
| Oct 26 | $1,231 | Nov 11 (16 days) | Tokyo round trip |
| Oct 27 | $1,231 | Nov 12 (16 days) | Tokyo round trip |
| Oct 28 | $1,377 | Nov 13 (16 days) | Tokyo round trip |
| Oct 29 | $1,966 | Nov 12 (14 days) | Osaka/Kyoto, two one-ways |

One-way prices by flight date.

| Date | To Tokyo | To Osaka/Kyoto | Home from Osaka/Kyoto |
|---|---:|---:|---:|
| Oct 1 | $739 | $597 | — |
| Oct 2 | $719 | $597 | — |
| Oct 3 | $779 | $597 | — |
| Oct 4 | $719 | $597 | — |
| Oct 5 | $719 | $597 | — |
| Oct 6 | $817 | $597 | — |
| Oct 7 | $767 | $832 | — |
| Oct 8 | $739 | $702 | — |
| Oct 9 | $719 | $702 | — |
| Oct 10 | $779 | $597 | — |
| Oct 11 | $748 | $597 | — |
| Oct 12 | $748 | $597 | — |
| Oct 13 | $779 | $597 | — |
| Oct 14 | $719 | $597 | — |
| Oct 15 | $739 | $597 | $1,291 |
| Oct 16 | $719 | $597 | $1,345 |
| Oct 17 | $779 | $597 | $1,353 |
| Oct 18 | $602 | $597 | $1,291 |
| Oct 19 | $589 | $597 | $1,226 |
| Oct 20 | $589 | $597 | $1,291 |
| Oct 21 | $589 | $597 | $1,284 |
| Oct 22 | $589 | $597 | $1,291 |
| Oct 23 | $589 | $597 | $1,345 |
| Oct 24 | $602 | $597 | $1,353 |
| Oct 25 | $589 | $597 | $1,291 |
| Oct 26 | $589 | $597 | $1,226 |
| Oct 27 | $589 | $597 | $1,291 |
| Oct 28 | $589 | $597 | $1,284 |
| Oct 29 | $605 | $597 | $1,291 |
| Oct 30 | $589 | $600 | $1,345 |
| Oct 31 | $589 | $597 | $1,199 |
| Nov 1 | $589 | $597 | $1,291 |
| Nov 2 | $589 | $831 | $1,226 |
| Nov 3 | $589 | $662 | $1,291 |
| Nov 4 | $589 | $831 | $1,226 |
| Nov 5 | $589 | $702 | $1,369 |
| Nov 6 | $589 | $702 | $1,345 |
| Nov 7 | $589 | $662 | $1,279 |
| Nov 8 | $589 | $597 | $1,291 |
| Nov 9 | $589 | $597 | $874 |
| Nov 10 | $589 | $600 | $1,291 |
| Nov 11 | $589 | $832 | $1,226 |
| Nov 12 | $589 | — | $1,369 |
| Nov 13 | $814 | — | — |
| Nov 14 | $831 | — | — |

Best fare by day checked.

| Checked | Best fare | Route | Dates | Priced on |
|---|---:|---|---|---|
| Dec 19 | $1,231 | Tokyo round trip | Oct 19 → Nov 4 (16 days) | Dec 18 |
| Dec 18 | $1,231 | Tokyo round trip | Oct 19 → Nov 4 (16 days) | Dec 18 |
| Dec 17 | $1,471 | Osaka/Kyoto, two one-ways | Oct 22 → Nov 9 (18 days) | Dec 16 |
| Dec 16 | $1,513 | into Osaka/Kyoto, home from Tokyo | Oct 14 → Nov 1 (18 days) | Dec 12 |
| Dec 13 | $1,316 | Tokyo round trip | Oct 12 → 26 (14 days) | Dec 10 |
| Dec 12 | $1,316 | Tokyo round trip | Oct 12 → 26 (14 days) | Dec 10 |
| Dec 11 | $1,316 | Tokyo round trip | Oct 12 → 26 (14 days) | Dec 10 |
| Dec 10 | $1,316 | Tokyo round trip | Oct 12 → 26 (14 days) | Dec 10 |

</details>

## Palm Beach (DJT)

![Cheapest fare from Palm Beach by day checked](charts/DJT-trend.svg)

![Price from Palm Beach by departure date](charts/DJT-dates.svg)

**Cheapest by route**

| Route | Best fare | Dates | Tickets |
|---|---:|---|---|
| Round trip, Tokyo | $1,388 | Oct 25 → Nov 10 (16 days) | one round-trip ticket |
| Round trip, Osaka/Kyoto | $1,569 | Oct 3 → 19 (16 days) | one round-trip ticket |
| Into Tokyo, home from Osaka/Kyoto | — | not priced yet | |
| Into Osaka/Kyoto, home from Tokyo | — | not priced yet | |

<details>
<summary>Table view</summary>

Cheapest way to go for each departure date.

| Departs | Best fare | Back | Route |
|---|---:|---|---|
| Oct 1 | $1,649 | Oct 17 (16 days) | Osaka/Kyoto round trip |
| Oct 2 | $1,609 | Oct 18 (16 days) | Osaka/Kyoto round trip |
| Oct 3 | $1,567 | Oct 19 (16 days) | Tokyo round trip |
| Oct 4 | $1,567 | Oct 20 (16 days) | Tokyo round trip |
| Oct 5 | $1,567 | Oct 21 (16 days) | Tokyo round trip |
| Oct 6 | $1,567 | Oct 22 (16 days) | Tokyo round trip |
| Oct 7 | $1,624 | Oct 22 (15 days) | Osaka/Kyoto round trip |
| Oct 8 | $1,649 | Oct 24 (16 days) | Osaka/Kyoto round trip |
| Oct 9 | $1,609 | Oct 25 (16 days) | Osaka/Kyoto round trip |
| Oct 10 | $1,567 | Oct 26 (16 days) | Tokyo round trip |
| Oct 11 | $1,567 | Oct 27 (16 days) | Tokyo round trip |
| Oct 12 | $1,567 | Oct 28 (16 days) | Tokyo round trip |
| Oct 13 | $1,567 | Oct 29 (16 days) | Tokyo round trip |
| Oct 14 | $1,624 | Oct 29 (15 days) | Osaka/Kyoto round trip |
| Oct 15 | $1,649 | Oct 31 (16 days) | Osaka/Kyoto round trip |
| Oct 16 | $1,609 | Nov 1 (16 days) | Osaka/Kyoto round trip |
| Oct 17 | $1,567 | Nov 2 (16 days) | Tokyo round trip |
| Oct 18 | $1,479 | Nov 3 (16 days) | Tokyo round trip |
| Oct 19 | $1,529 | Nov 4 (16 days) | Tokyo round trip |
| Oct 20 | $1,529 | Nov 5 (16 days) | Tokyo round trip |
| Oct 21 | $1,529 | Nov 6 (16 days) | Tokyo round trip |
| Oct 22 | $1,529 | Nov 7 (16 days) | Tokyo round trip |
| Oct 23 | $1,515 | Nov 8 (16 days) | Tokyo round trip |
| Oct 24 | $1,529 | Nov 9 (16 days) | Tokyo round trip |
| Oct 25 | $1,388 | Nov 10 (16 days) | Tokyo round trip |
| Oct 26 | $1,388 | Nov 11 (16 days) | Tokyo round trip |
| Oct 27 | $1,515 | Nov 12 (16 days) | Tokyo round trip |
| Oct 28 | $1,667 | Nov 13 (16 days) | Tokyo round trip |
| Oct 29 | $1,649 | Nov 14 (16 days) | Osaka/Kyoto round trip |

One-way prices by flight date.

| Date | Home from Tokyo | Home from Osaka/Kyoto |
|---|---:|---:|
| Oct 15 | $1,121 | $1,168 |
| Oct 16 | $1,185 | $1,233 |
| Oct 17 | $1,185 | $1,233 |
| Oct 18 | $1,121 | $1,323 |
| Oct 19 | $1,121 | $1,168 |
| Oct 20 | $1,121 | $1,168 |
| Oct 21 | $1,122 | $1,168 |
| Oct 22 | $1,122 | $1,505 |
| Oct 23 | $1,185 | $1,388 |
| Oct 24 | $1,185 | $1,233 |
| Oct 25 | $1,122 | $1,168 |
| Oct 26 | $1,122 | $1,168 |
| Oct 27 | $1,122 | $1,168 |
| Oct 28 | $1,122 | $1,168 |
| Oct 29 | $1,122 | $1,168 |
| Oct 30 | $1,185 | $1,353 |
| Oct 31 | $1,185 | $1,233 |
| Nov 1 | $1,121 | $1,168 |
| Nov 2 | $1,121 | $1,168 |
| Nov 3 | $1,122 | $1,168 |
| Nov 4 | $1,121 | $1,168 |
| Nov 5 | $1,121 | $1,168 |
| Nov 6 | $1,185 | $1,233 |
| Nov 7 | $1,185 | $1,233 |
| Nov 8 | $1,121 | $1,168 |
| Nov 9 | $1,121 | $1,168 |
| Nov 10 | $1,121 | $1,168 |
| Nov 11 | $1,121 | $1,168 |
| Nov 12 | — | $1,168 |

Best fare by day checked.

| Checked | Best fare | Route | Dates | Priced on |
|---|---:|---|---|---|
| Dec 19 | $1,388 | Tokyo round trip | Oct 25 → Nov 10 (16 days) | Dec 18 |
| Dec 18 | $1,388 | Tokyo round trip | Oct 25 → Nov 10 (16 days) | Dec 18 |
| Dec 17 | $1,574 | Osaka/Kyoto round trip | Oct 4 → 19 (15 days) | Dec 15 |
| Dec 16 | $1,574 | Osaka/Kyoto round trip | Oct 4 → 19 (15 days) | Dec 15 |
| Dec 15 | $1,574 | Osaka/Kyoto round trip | Oct 4 → 19 (15 days) | Dec 15 |
| Dec 13 | $1,567 | Tokyo round trip | Oct 5 → 19 (14 days) | Dec 10 |
| Dec 12 | $1,567 | Tokyo round trip | Oct 5 → 19 (14 days) | Dec 10 |
| Dec 11 | $1,567 | Tokyo round trip | Oct 5 → 19 (14 days) | Dec 10 |
| Dec 10 | $1,567 | Tokyo round trip | Oct 5 → 19 (14 days) | Dec 10 |

</details>

## Brisbane (BNE)

![Cheapest fare from Brisbane by day checked](charts/BNE-trend.svg)

![Price from Brisbane by departure date](charts/BNE-dates.svg)

**Cheapest by route**

| Route | Best fare | Dates | Tickets |
|---|---:|---|---|
| Round trip, Tokyo | $791 | Oct 7 → 23 (16 days) | one round-trip ticket |
| Round trip, Osaka/Kyoto | $789 | Oct 3 → 19 (16 days) | one round-trip ticket |
| Into Tokyo, home from Osaka/Kyoto | $802 | Oct 4 → 18 (14 days) | $290 out Oct 4 + $512 home Oct 18 |
| Into Osaka/Kyoto, home from Tokyo | — | not priced yet | |

<details>
<summary>Table view</summary>

Cheapest way to go for each departure date.

| Departs | Best fare | Back | Route |
|---|---:|---|---|
| Oct 1 | $795 | Oct 17 (16 days) | Osaka/Kyoto round trip |
| Oct 2 | $804 | Oct 17 (15 days) | Osaka/Kyoto round trip |
| Oct 3 | $789 | Oct 19 (16 days) | Osaka/Kyoto round trip |
| Oct 4 | $792 | Oct 19 (15 days) | Osaka/Kyoto round trip |
| Oct 5 | $799 | Oct 19 (14 days) | Tokyo, two one-ways |
| Oct 6 | $806 | Oct 20 (14 days) | Tokyo, two one-ways |
| Oct 7 | $791 | Oct 23 (16 days) | Tokyo round trip |
| Oct 8 | $819 | Oct 22 (14 days) | Tokyo, two one-ways |
| Oct 9 | $832 | Oct 23 (14 days) | Tokyo, two one-ways |
| Oct 10 | $885 | Oct 26 (16 days) | Tokyo round trip |
| Oct 11 | $804 | Oct 27 (16 days) | Tokyo round trip |
| Oct 12 | $828 | Oct 28 (16 days) | Osaka/Kyoto round trip |
| Oct 13 | $825 | Oct 27 (14 days) | Tokyo, two one-ways |
| Oct 14 | $804 | Oct 29 (15 days) | Osaka/Kyoto round trip |
| Oct 15 | $836 | Oct 30 (15 days) | Osaka/Kyoto round trip |
| Oct 16 | $835 | Oct 31 (15 days) | Osaka/Kyoto round trip |
| Oct 17 | $836 | Nov 1 (15 days) | Osaka/Kyoto round trip |
| Oct 18 | $836 | Nov 3 (16 days) | Tokyo round trip |
| Oct 19 | $836 | Nov 3 (15 days) | Osaka/Kyoto round trip |
| Oct 20 | $860 | Nov 5 (16 days) | Tokyo round trip |
| Oct 21 | $835 | Nov 5 (15 days) | Osaka/Kyoto round trip |
| Oct 22 | $836 | Nov 6 (15 days) | Osaka/Kyoto round trip |
| Oct 23 | $804 | Nov 7 (15 days) | Osaka/Kyoto round trip |
| Oct 24 | $836 | Nov 8 (15 days) | Osaka/Kyoto round trip |
| Oct 25 | $804 | Nov 10 (16 days) | Tokyo round trip |
| Oct 26 | $836 | Nov 10 (15 days) | Osaka/Kyoto round trip |
| Oct 27 | $860 | Nov 12 (16 days) | Tokyo round trip |
| Oct 28 | $838 | Nov 13 (16 days) | Tokyo round trip |
| Oct 29 | $841 | Nov 14 (16 days) | Osaka/Kyoto round trip |

One-way prices by flight date.

| Date | To Tokyo | Home from Tokyo | Home from Osaka/Kyoto |
|---|---:|---:|---:|
| Oct 1 | $297 | — | — |
| Oct 2 | $363 | — | — |
| Oct 3 | $334 | — | — |
| Oct 4 | $290 | — | — |
| Oct 5 | $290 | — | — |
| Oct 6 | $297 | — | — |
| Oct 7 | $330 | — | — |
| Oct 8 | $310 | — | — |
| Oct 9 | $323 | — | — |
| Oct 10 | $413 | — | — |
| Oct 11 | $413 | — | — |
| Oct 12 | $330 | — | — |
| Oct 13 | $316 | — | — |
| Oct 14 | $349 | — | — |
| Oct 15 | $495 | $585 | $676 |
| Oct 16 | $349 | $540 | $676 |
| Oct 17 | $499 | $509 | $512 |
| Oct 18 | $508 | $509 | $512 |
| Oct 19 | $508 | $509 | $512 |
| Oct 20 | $530 | $509 | $512 |
| Oct 21 | $508 | $509 | $648 |
| Oct 22 | $508 | $509 | $676 |
| Oct 23 | $478 | $509 | $676 |
| Oct 24 | $508 | $509 | $550 |
| Oct 25 | $478 | $509 | $550 |
| Oct 26 | $508 | $509 | $552 |
| Oct 27 | $530 | $509 | $512 |
| Oct 28 | $478 | $509 | $512 |
| Oct 29 | $508 | $509 | $512 |
| Oct 30 | $508 | $540 | $520 |
| Oct 31 | $508 | $645 | $648 |
| Nov 1 | $508 | $509 | $512 |
| Nov 2 | $508 | $540 | $648 |
| Nov 3 | $592 | $509 | $512 |
| Nov 4 | $487 | $524 | $527 |
| Nov 5 | $508 | $509 | $512 |
| Nov 6 | $487 | $524 | $527 |
| Nov 7 | $508 | $524 | $527 |
| Nov 8 | $478 | $509 | $512 |
| Nov 9 | $508 | $524 | $527 |
| Nov 10 | $592 | $509 | $512 |
| Nov 11 | $487 | $524 | $527 |
| Nov 12 | $508 | $509 | $512 |
| Nov 13 | $478 | — | — |
| Nov 14 | $508 | — | — |

Best fare by day checked.

| Checked | Best fare | Route | Dates | Priced on |
|---|---:|---|---|---|
| Dec 19 | $789 | Osaka/Kyoto round trip | Oct 3 → 19 (16 days) | Dec 19 |
| Dec 18 | $791 | Tokyo round trip | Oct 7 → 23 (16 days) | Dec 18 |
| Dec 17 | $792 | Osaka/Kyoto round trip | Oct 4 → 19 (15 days) | Dec 15 |
| Dec 15 | $792 | Osaka/Kyoto round trip | Oct 4 → 19 (15 days) | Dec 15 |
| Dec 13 | $795 | into Osaka/Kyoto, home from Tokyo | Oct 4 → 18 (14 days) | Dec 12 |
| Dec 12 | $796 | into Osaka/Kyoto, home from Tokyo | Oct 4 → 18 (14 days) | Dec 9 |
| Dec 11 | $798 | into Osaka/Kyoto, home from Tokyo | Oct 4 → 18 (14 days) | Dec 7 |
| Dec 10 | $798 | into Osaka/Kyoto, home from Tokyo | Oct 4 → 18 (14 days) | Dec 7 |
| Dec 9 | $798 | into Osaka/Kyoto, home from Tokyo | Oct 4 → 18 (14 days) | Dec 7 |
| Dec 8 | $799 | into Osaka/Kyoto, home from Tokyo | Oct 4 → 18 (14 days) | Dec 7 |
| Dec 7 | $799 | into Osaka/Kyoto, home from Tokyo | Oct 4 → 18 (14 days) | Dec 5 |
| Dec 6 | $799 | into Osaka/Kyoto, home from Tokyo | Oct 1 → 17 (16 days) | Dec 4 |
| Dec 5 | $799 | into Osaka/Kyoto, home from Tokyo | Oct 1 → 17 (16 days) | Dec 4 |
| Dec 4 | $661 | into Osaka/Kyoto, home from Tokyo | Oct 1 → 16 (15 days) | Dec 2 |
| Dec 3 | $814 | Tokyo round trip | Oct 1 → 16 (15 days) | Dec 3 |

</details>

---

Last run used 8 searches · 138 of the 250-search monthly budget used this month (at most 8 a day) · SerpApi reports 105 left.

- DJT → Tokyo, one-way: no prices returned (Google Flights Calendar hasn't returned any results for this query.).
