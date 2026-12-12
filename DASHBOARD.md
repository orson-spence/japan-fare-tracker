# Japan fare tracker

Cheapest economy fares for 1 adult: 14–18-day trips leaving **Oct 1 – Nov 15, 2027**, to Tokyo or Osaka/Kyoto. It prices round trips and one-way flights out and home, so a trip can land in one city and leave from another. Each fare is re-priced every 4 days (8 searches a day). Prices are from Google Flights (via SerpApi). Updated Fri, Dec 11, 2026.

| From | Best fare now | Route | Dates | Since last check | Lowest seen | Trend |
|---|---:|---|---|---|---:|---|
| Los Angeles (LAX) | **$827** | Tokyo round trip | Oct 6 → 20 (14 days) · priced Dec 10 | no change | $827 | `███▁▁▁▁▁▁` |
| New York JFK (JFK) | **$840** | Tokyo round trip | Oct 5 → 19 (14 days) · priced Dec 10 | no change | $840 | `▄▄▄▄▄▄▄▄▄` |
| Miami (MIA) | **$1,316** | Tokyo round trip | Oct 12 → 26 (14 days) · priced Dec 10 | no change | $1,316 | `▄▄` |
| Palm Beach (DJT) | **$1,567** | Tokyo round trip | Oct 5 → 19 (14 days) · priced Dec 10 | no change | $1,567 | `▄▄` |
| Brisbane (BNE) | **$798** | into Osaka/Kyoto, home from Tokyo | Oct 4 → 18 (14 days) · priced Dec 7 | no change | $661 | `█▁▇▇▇▇▇▇▇` |

## Los Angeles (LAX)

![Cheapest fare from Los Angeles by day checked](charts/LAX-trend.svg)

![Price from Los Angeles by departure date](charts/LAX-dates.svg)

**Cheapest by route**

| Route | Best fare | Dates | Tickets |
|---|---:|---|---|
| Round trip, Tokyo | $827 | Oct 6 → 20 (14 days) | one round-trip ticket |
| Round trip, Osaka/Kyoto | $829 | Oct 4 → 18 (14 days) | one round-trip ticket |
| Into Tokyo, home from Osaka/Kyoto | $1,078 | Oct 3 → 17 (14 days) | $423 out Oct 3 + $655 home Oct 17 |
| Into Osaka/Kyoto, home from Tokyo | $909 | Oct 3 → 17 (14 days) | $423 out Oct 3 + $486 home Oct 17 |

<details>
<summary>Table view</summary>

Cheapest way to go for each departure date.

| Departs | Best fare | Back | Route |
|---|---:|---|---|
| Oct 1 | $909 | Oct 15 (14 days) | Osaka/Kyoto round trip |
| Oct 2 | $959 | Oct 16 (14 days) | Tokyo round trip |
| Oct 3 | $907 | Oct 17 (14 days) | Tokyo round trip |
| Oct 4 | $829 | Oct 18 (14 days) | Osaka/Kyoto round trip |
| Oct 5 | $829 | Oct 19 (14 days) | Osaka/Kyoto round trip |
| Oct 6 | $827 | Oct 20 (14 days) | Tokyo round trip |
| Oct 7 | $946 | Oct 21 (14 days) | Tokyo, two one-ways |
| Oct 8 | $909 | Oct 22 (14 days) | Osaka/Kyoto round trip |
| Oct 9 | $959 | Oct 23 (14 days) | Tokyo round trip |
| Oct 10 | $907 | Oct 24 (14 days) | Tokyo round trip |
| Oct 11 | $878 | Oct 25 (14 days) | Tokyo round trip |
| Oct 12 | $878 | Oct 26 (14 days) | Tokyo round trip |
| Oct 13 | $827 | Oct 27 (14 days) | Tokyo round trip |
| Oct 14 | $977 | Oct 28 (14 days) | Tokyo round trip |
| Oct 15 | $959 | Oct 29 (14 days) | Tokyo round trip |
| Oct 16 | $959 | Oct 30 (14 days) | Tokyo round trip |
| Oct 17 | $1,014 | Nov 2 (16 days) | Tokyo, two one-ways |
| Oct 18 | $976 | Nov 1 (14 days) | Tokyo round trip |
| Oct 19 | $976 | Nov 2 (14 days) | Tokyo round trip |
| Oct 20 | $976 | Nov 3 (14 days) | Tokyo round trip |
| Oct 21 | $1,067 | Nov 4 (14 days) | Tokyo round trip |
| Oct 22 | $1,076 | Nov 5 (14 days) | Tokyo round trip |

One-way prices by flight date.

| Date | To Tokyo | To Osaka/Kyoto | Home from Tokyo | Home from Osaka/Kyoto |
|---|---:|---:|---:|---:|
| Oct 1 | $475 | $475 | — | — |
| Oct 2 | $475 | $475 | — | — |
| Oct 3 | $423 | $423 | — | — |
| Oct 4 | $423 | $423 | — | — |
| Oct 5 | $423 | $423 | — | — |
| Oct 6 | $423 | $423 | — | — |
| Oct 7 | $460 | $497 | — | — |
| Oct 8 | $475 | $475 | — | — |
| Oct 9 | $475 | $475 | — | — |
| Oct 10 | $423 | $423 | — | — |
| Oct 11 | $423 | $423 | — | — |
| Oct 12 | $423 | $423 | — | — |
| Oct 13 | $423 | $423 | — | — |
| Oct 14 | $497 | $497 | — | — |
| Oct 15 | $475 | $540 | $486 | $655 |
| Oct 16 | $475 | $475 | $486 | $655 |
| Oct 17 | $423 | $423 | $486 | $655 |
| Oct 18 | $423 | $423 | $486 | $655 |
| Oct 19 | $497 | $497 | $486 | $655 |
| Oct 20 | $497 | $497 | $486 | $655 |
| Oct 21 | $497 | $497 | $486 | $655 |
| Oct 22 | $534 | $557 | $486 | $655 |
| Oct 23 | $534 | $557 | $486 | $655 |
| Oct 24 | $534 | $557 | $486 | $655 |
| Oct 25 | $497 | $497 | $486 | $655 |
| Oct 26 | $497 | $497 | $486 | $655 |
| Oct 27 | $497 | $497 | $486 | $655 |
| Oct 28 | $534 | $497 | $486 | $710 |
| Oct 29 | $475 | $580 | $486 | $715 |
| Oct 30 | $499 | $475 | $486 | $715 |
| Oct 31 | $423 | $423 | $654 | $715 |
| Nov 1 | $423 | $423 | $614 | $715 |
| Nov 2 | $497 | $497 | $591 | $715 |
| Nov 3 | $497 | $497 | $739 | $715 |
| Nov 4 | $497 | $497 | — | $715 |
| Nov 5 | $557 | $557 | — | — |
| Nov 6 | $542 | $557 | — | — |

Best fare by day checked.

| Checked | Best fare | Route | Dates | Priced on |
|---|---:|---|---|---|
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
| Round trip, Tokyo | $840 | Oct 5 → 19 (14 days) | one round-trip ticket |
| Round trip, Osaka/Kyoto | $840 | Oct 5 → 19 (14 days) | one round-trip ticket |
| Into Tokyo, home from Osaka/Kyoto | $1,138 | Oct 3 → 18 (15 days) | $471 out Oct 3 + $667 home Oct 18 |
| Into Osaka/Kyoto, home from Tokyo | $951 | Oct 5 → 19 (14 days) | $417 out Oct 5 + $534 home Oct 19 |

<details>
<summary>Table view</summary>

Cheapest way to go for each departure date.

| Departs | Best fare | Back | Route |
|---|---:|---|---|
| Oct 1 | $1,044 | Oct 15 (14 days) | Tokyo, two one-ways |
| Oct 2 | $1,151 | Oct 16 (14 days) | Tokyo, two one-ways |
| Oct 3 | $1,005 | Oct 17 (14 days) | Tokyo, two one-ways |
| Oct 4 | $1,078 | Oct 18 (14 days) | Osaka/Kyoto round trip |
| Oct 5 | $840 | Oct 19 (14 days) | Tokyo round trip |
| Oct 6 | $1,179 | Oct 20 (14 days) | Osaka/Kyoto round trip |
| Oct 7 | $1,236 | Oct 21 (14 days) | into Osaka/Kyoto, home from Tokyo |
| Oct 8 | $1,196 | Oct 22 (14 days) | Tokyo, two one-ways |
| Oct 9 | $1,151 | Oct 23 (14 days) | Tokyo, two one-ways |
| Oct 10 | $1,035 | Oct 24 (14 days) | into Osaka/Kyoto, home from Tokyo |
| Oct 11 | $1,122 | Oct 25 (14 days) | Osaka/Kyoto round trip |
| Oct 12 | $840 | Oct 26 (14 days) | Tokyo round trip |
| Oct 13 | $1,122 | Oct 27 (14 days) | Osaka/Kyoto round trip |
| Oct 14 | $1,179 | Oct 28 (14 days) | Osaka/Kyoto round trip |
| Oct 15 | $1,151 | Oct 29 (14 days) | Tokyo, two one-ways |
| Oct 16 | $1,151 | Oct 30 (14 days) | Tokyo, two one-ways |
| Oct 17 | $1,005 | Oct 31 (14 days) | Tokyo, two one-ways |
| Oct 18 | $1,075 | Nov 1 (14 days) | Tokyo round trip |
| Oct 19 | $1,005 | Nov 2 (14 days) | Tokyo, two one-ways |
| Oct 20 | $1,136 | Nov 3 (14 days) | Tokyo, two one-ways |
| Oct 21 | $1,179 | Nov 4 (14 days) | Osaka/Kyoto round trip |
| Oct 22 | $1,175 | Nov 5 (14 days) | Tokyo round trip |

One-way prices by flight date.

| Date | To Tokyo | To Osaka/Kyoto | Home from Tokyo | Home from Osaka/Kyoto |
|---|---:|---:|---:|---:|
| Oct 1 | $510 | $617 | — | — |
| Oct 2 | $617 | $617 | — | — |
| Oct 3 | $471 | $501 | — | — |
| Oct 4 | $602 | $610 | — | — |
| Oct 5 | $471 | $417 | — | — |
| Oct 6 | $722 | $678 | — | — |
| Oct 7 | $728 | $702 | — | — |
| Oct 8 | $662 | $670 | — | — |
| Oct 9 | $617 | $617 | — | — |
| Oct 10 | $617 | $501 | — | — |
| Oct 11 | $602 | $610 | — | — |
| Oct 12 | $471 | $417 | — | — |
| Oct 13 | $602 | $610 | — | — |
| Oct 14 | $722 | $678 | — | — |
| Oct 15 | $617 | $670 | $534 | $760 |
| Oct 16 | $617 | $617 | $534 | $667 |
| Oct 17 | $471 | $501 | $534 | $760 |
| Oct 18 | $602 | $610 | $534 | $667 |
| Oct 19 | $471 | $501 | $534 | $667 |
| Oct 20 | $602 | $610 | $534 | $760 |
| Oct 21 | $651 | $678 | $534 | $667 |
| Oct 22 | $617 | $617 | $534 | $760 |
| Oct 23 | $617 | $617 | $534 | $667 |
| Oct 24 | $617 | $617 | $534 | $760 |
| Oct 25 | $557 | $610 | $534 | $667 |
| Oct 26 | $557 | $610 | $534 | $667 |
| Oct 27 | $557 | $610 | $534 | $760 |
| Oct 28 | $602 | $678 | $534 | $667 |
| Oct 29 | $617 | $617 | $534 | $760 |
| Oct 30 | $617 | $617 | $534 | $667 |
| Oct 31 | $471 | $501 | $534 | $760 |
| Nov 1 | $557 | $557 | $534 | $813 |
| Nov 2 | $471 | $837 | $534 | $819 |
| Nov 3 | $557 | — | $534 | $813 |
| Nov 4 | $557 | — | — | $670 |
| Nov 5 | $617 | — | — | — |
| Nov 6 | $617 | — | — | — |

Best fare by day checked.

| Checked | Best fare | Route | Dates | Priced on |
|---|---:|---|---|---|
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
| Round trip, Tokyo | $1,316 | Oct 12 → 26 (14 days) | one round-trip ticket |
| Round trip, Osaka/Kyoto | $1,598 | Oct 5 → 19 (14 days) | one round-trip ticket |
| Into Tokyo, home from Osaka/Kyoto | $1,652 | Oct 2 → 17 (15 days) | $777 out Oct 2 + $875 home Oct 17 |
| Into Osaka/Kyoto, home from Tokyo | — | not priced yet | |

<details>
<summary>Table view</summary>

Cheapest way to go for each departure date.

| Departs | Best fare | Back | Route |
|---|---:|---|---|
| Oct 1 | $1,357 | Oct 15 (14 days) | Tokyo round trip |
| Oct 2 | $1,417 | Oct 16 (14 days) | Tokyo round trip |
| Oct 3 | $1,377 | Oct 17 (14 days) | Tokyo round trip |
| Oct 4 | $1,420 | Oct 18 (14 days) | Tokyo round trip |
| Oct 5 | $1,317 | Oct 19 (14 days) | Tokyo round trip |
| Oct 6 | $1,317 | Oct 20 (14 days) | Tokyo round trip |
| Oct 7 | $1,381 | Oct 21 (14 days) | Tokyo round trip |
| Oct 8 | $1,658 | Oct 22 (14 days) | Tokyo round trip |
| Oct 9 | $1,507 | Oct 23 (14 days) | Tokyo round trip |
| Oct 10 | $1,377 | Oct 24 (14 days) | Tokyo round trip |
| Oct 11 | $1,510 | Oct 25 (14 days) | Tokyo round trip |
| Oct 12 | $1,316 | Oct 26 (14 days) | Tokyo round trip |
| Oct 13 | $1,317 | Oct 27 (14 days) | Tokyo round trip |
| Oct 14 | $1,381 | Oct 28 (14 days) | Tokyo round trip |
| Oct 15 | $1,421 | Oct 29 (14 days) | Tokyo round trip |
| Oct 16 | $1,417 | Oct 30 (14 days) | Tokyo round trip |
| Oct 17 | $1,377 | Oct 31 (14 days) | Tokyo round trip |
| Oct 18 | $1,420 | Nov 1 (14 days) | Tokyo round trip |
| Oct 19 | $1,316 | Nov 2 (14 days) | Tokyo round trip |
| Oct 20 | $1,317 | Nov 3 (14 days) | Tokyo round trip |
| Oct 21 | $1,317 | Nov 4 (14 days) | Tokyo round trip |
| Oct 22 | $1,510 | Nov 5 (14 days) | Tokyo round trip |

One-way prices by flight date.

| Date | To Tokyo | Home from Osaka/Kyoto |
|---|---:|---:|
| Oct 1 | $796 | — |
| Oct 2 | $777 | — |
| Oct 3 | $817 | — |
| Oct 4 | $777 | — |
| Oct 5 | $777 | — |
| Oct 6 | $817 | — |
| Oct 7 | $817 | — |
| Oct 8 | $796 | — |
| Oct 9 | $777 | — |
| Oct 10 | $817 | — |
| Oct 11 | $777 | — |
| Oct 12 | $777 | — |
| Oct 13 | $796 | — |
| Oct 14 | $777 | — |
| Oct 15 | $796 | $1,221 |
| Oct 16 | $777 | $1,303 |
| Oct 17 | $817 | $875 |
| Oct 18 | $777 | $875 |
| Oct 19 | $777 | $875 |
| Oct 20 | $817 | $1,184 |
| Oct 21 | $817 | $1,229 |
| Oct 22 | $796 | $1,283 |
| Oct 23 | $777 | $934 |
| Oct 24 | $817 | $934 |
| Oct 25 | $777 | $875 |
| Oct 26 | $777 | $875 |
| Oct 27 | $817 | $1,184 |
| Oct 28 | $777 | $1,229 |
| Oct 29 | $796 | $1,283 |
| Oct 30 | $777 | $934 |
| Oct 31 | $817 | $875 |
| Nov 1 | $777 | $875 |
| Nov 2 | $777 | $875 |
| Nov 3 | $817 | $1,283 |
| Nov 4 | $777 | $1,229 |
| Nov 5 | $796 | — |
| Nov 6 | $863 | — |

Best fare by day checked.

| Checked | Best fare | Route | Dates | Priced on |
|---|---:|---|---|---|
| Dec 11 | $1,316 | Tokyo round trip | Oct 12 → 26 (14 days) | Dec 10 |
| Dec 10 | $1,316 | Tokyo round trip | Oct 12 → 26 (14 days) | Dec 10 |

</details>

## Palm Beach (DJT)

![Cheapest fare from Palm Beach by day checked](charts/DJT-trend.svg)

![Price from Palm Beach by departure date](charts/DJT-dates.svg)

**Cheapest by route**

| Route | Best fare | Dates | Tickets |
|---|---:|---|---|
| Round trip, Tokyo | $1,567 | Oct 5 → 19 (14 days) | one round-trip ticket |
| Round trip, Osaka/Kyoto | — | not priced yet | |
| Into Tokyo, home from Osaka/Kyoto | $1,906 | Oct 18 → Nov 1 (14 days) | $735 out Oct 18 + $1,171 home Nov 1 |
| Into Osaka/Kyoto, home from Tokyo | — | not priced yet | |

<details>
<summary>Table view</summary>

Cheapest way to go for each departure date.

| Departs | Best fare | Back | Route |
|---|---:|---|---|
| Oct 1 | $1,617 | Oct 15 (14 days) | Tokyo round trip |
| Oct 2 | $1,625 | Oct 16 (14 days) | Tokyo round trip |
| Oct 3 | $1,617 | Oct 17 (14 days) | Tokyo round trip |
| Oct 4 | $1,617 | Oct 18 (14 days) | Tokyo round trip |
| Oct 5 | $1,567 | Oct 19 (14 days) | Tokyo round trip |
| Oct 6 | $1,567 | Oct 20 (14 days) | Tokyo round trip |
| Oct 7 | $1,617 | Oct 21 (14 days) | Tokyo round trip |
| Oct 8 | $1,617 | Oct 22 (14 days) | Tokyo round trip |
| Oct 9 | $1,625 | Oct 23 (14 days) | Tokyo round trip |
| Oct 10 | $1,617 | Oct 24 (14 days) | Tokyo round trip |
| Oct 11 | $1,617 | Oct 25 (14 days) | Tokyo round trip |
| Oct 12 | $1,567 | Oct 26 (14 days) | Tokyo round trip |
| Oct 13 | $1,567 | Oct 27 (14 days) | Tokyo round trip |
| Oct 14 | $1,617 | Oct 28 (14 days) | Tokyo round trip |
| Oct 15 | $1,617 | Oct 29 (14 days) | Tokyo round trip |
| Oct 16 | $1,667 | Oct 30 (14 days) | Tokyo round trip |
| Oct 17 | $1,617 | Oct 31 (14 days) | Tokyo round trip |
| Oct 18 | $1,617 | Nov 1 (14 days) | Tokyo round trip |
| Oct 19 | $1,567 | Nov 2 (14 days) | Tokyo round trip |
| Oct 20 | $1,567 | Nov 3 (14 days) | Tokyo round trip |
| Oct 21 | $1,617 | Nov 4 (14 days) | Tokyo round trip |
| Oct 22 | $1,617 | Nov 5 (14 days) | Tokyo round trip |

One-way prices by flight date.

| Date | To Tokyo | Home from Osaka/Kyoto |
|---|---:|---:|
| Oct 1 | $957 | — |
| Oct 2 | $907 | — |
| Oct 3 | $907 | — |
| Oct 4 | $907 | — |
| Oct 5 | $907 | — |
| Oct 6 | $907 | — |
| Oct 7 | $957 | — |
| Oct 8 | $957 | — |
| Oct 9 | $907 | — |
| Oct 10 | $907 | — |
| Oct 11 | $907 | — |
| Oct 12 | $907 | — |
| Oct 13 | $907 | — |
| Oct 14 | $957 | — |
| Oct 15 | $957 | $1,171 |
| Oct 16 | $907 | $1,236 |
| Oct 17 | $907 | $1,236 |
| Oct 18 | $735 | $1,326 |
| Oct 19 | $735 | $1,171 |
| Oct 20 | $735 | $1,171 |
| Oct 21 | $735 | $1,171 |
| Oct 22 | $735 | $1,509 |
| Oct 23 | $595 | $1,391 |
| Oct 24 | $735 | $1,236 |
| Oct 25 | $595 | $1,171 |
| Oct 26 | $595 | $1,171 |
| Oct 27 | $595 | $1,171 |
| Oct 28 | $595 | $1,171 |
| Oct 29 | $608 | $1,171 |
| Oct 30 | $595 | $1,357 |
| Oct 31 | $749 | $1,391 |
| Nov 1 | $749 | $1,171 |
| Nov 2 | $749 | $1,171 |
| Nov 3 | $749 | $1,171 |
| Nov 4 | $749 | $1,171 |
| Nov 5 | $749 | — |
| Nov 6 | $749 | — |

Best fare by day checked.

| Checked | Best fare | Route | Dates | Priced on |
|---|---:|---|---|---|
| Dec 11 | $1,567 | Tokyo round trip | Oct 5 → 19 (14 days) | Dec 10 |
| Dec 10 | $1,567 | Tokyo round trip | Oct 5 → 19 (14 days) | Dec 10 |

</details>

## Brisbane (BNE)

![Cheapest fare from Brisbane by day checked](charts/BNE-trend.svg)

![Price from Brisbane by departure date](charts/BNE-dates.svg)

**Cheapest by route**

| Route | Best fare | Dates | Tickets |
|---|---:|---|---|
| Round trip, Tokyo | $834 | Oct 6 → 20 (14 days) | one round-trip ticket |
| Round trip, Osaka/Kyoto | $799 | Oct 4 → 18 (14 days) | one round-trip ticket |
| Into Tokyo, home from Osaka/Kyoto | $846 | Oct 5 → 19 (14 days) | $333 out Oct 5 + $513 home Oct 19 |
| Into Osaka/Kyoto, home from Tokyo | $798 | Oct 4 → 18 (14 days) | $288 out Oct 4 + $510 home Oct 18 |

<details>
<summary>Table view</summary>

Cheapest way to go for each departure date.

| Departs | Best fare | Back | Route |
|---|---:|---|---|
| Oct 1 | $817 | Oct 17 (16 days) | into Osaka/Kyoto, home from Tokyo |
| Oct 2 | $828 | Oct 17 (15 days) | into Osaka/Kyoto, home from Tokyo |
| Oct 3 | $810 | Oct 17 (14 days) | into Osaka/Kyoto, home from Tokyo |
| Oct 4 | $798 | Oct 18 (14 days) | into Osaka/Kyoto, home from Tokyo |
| Oct 5 | $843 | Oct 19 (14 days) | Tokyo, two one-ways |
| Oct 6 | $799 | Oct 20 (14 days) | Osaka/Kyoto round trip |
| Oct 7 | $838 | Oct 21 (14 days) | Tokyo round trip |
| Oct 8 | $838 | Oct 22 (14 days) | Tokyo round trip |
| Oct 9 | $838 | Oct 23 (14 days) | Tokyo round trip |
| Oct 10 | $858 | Oct 24 (14 days) | Tokyo round trip |
| Oct 11 | $858 | Oct 25 (14 days) | Tokyo round trip |
| Oct 12 | $858 | Oct 26 (14 days) | Tokyo round trip |
| Oct 13 | $834 | Oct 27 (14 days) | Tokyo round trip |
| Oct 14 | $838 | Oct 28 (14 days) | Tokyo round trip |
| Oct 15 | $838 | Oct 29 (14 days) | Tokyo round trip |
| Oct 16 | $838 | Oct 30 (14 days) | Tokyo round trip |
| Oct 17 | $838 | Oct 31 (14 days) | Tokyo round trip |
| Oct 18 | $838 | Nov 1 (14 days) | Tokyo round trip |
| Oct 19 | $886 | Nov 2 (14 days) | Tokyo round trip |
| Oct 20 | $933 | Nov 3 (14 days) | Osaka/Kyoto round trip |
| Oct 21 | $838 | Nov 4 (14 days) | Tokyo round trip |
| Oct 22 | $838 | Nov 5 (14 days) | Tokyo round trip |
| Oct 23 | $848 | Nov 6 (14 days) | Osaka/Kyoto round trip |

One-way prices by flight date.

| Date | To Tokyo | To Osaka/Kyoto | Home from Tokyo | Home from Osaka/Kyoto |
|---|---:|---:|---:|---:|
| Oct 1 | $366 | $307 | — | — |
| Oct 2 | $392 | $318 | — | — |
| Oct 3 | $370 | $300 | — | — |
| Oct 4 | $339 | $288 | — | — |
| Oct 5 | $333 | $493 | — | — |
| Oct 6 | $333 | $536 | — | — |
| Oct 7 | $333 | $493 | — | — |
| Oct 8 | $379 | $493 | — | — |
| Oct 9 | $478 | $493 | — | — |
| Oct 10 | $498 | $536 | — | — |
| Oct 11 | $478 | $493 | — | — |
| Oct 12 | $512 | $493 | — | — |
| Oct 13 | $503 | $536 | — | — |
| Oct 14 | $491 | $493 | — | — |
| Oct 15 | $512 | $493 | $526 | $600 |
| Oct 16 | $512 | $493 | $542 | $678 |
| Oct 17 | $503 | $493 | $510 | $513 |
| Oct 18 | $512 | $493 | $510 | $513 |
| Oct 19 | $512 | $493 | $510 | $513 |
| Oct 20 | $534 | $536 | $510 | $513 |
| Oct 21 | $478 | $493 | $510 | $647 |
| Oct 22 | $512 | $493 | $510 | $573 |
| Oct 23 | $478 | $493 | $510 | $678 |
| Oct 24 | $512 | $493 | $510 | $573 |
| Oct 25 | $478 | $493 | $510 | $554 |
| Oct 26 | $512 | $493 | $510 | $554 |
| Oct 27 | $534 | $536 | $510 | $513 |
| Oct 28 | $478 | $493 | $510 | $513 |
| Oct 29 | $512 | $493 | $510 | $513 |
| Oct 30 | $512 | $493 | $542 | $554 |
| Oct 31 | $512 | $493 | $647 | $678 |
| Nov 1 | $512 | $514 | $601 | $650 |
| Nov 2 | $512 | $514 | $542 | $650 |
| Nov 3 | $598 | — | $601 | $711 |
| Nov 4 | $491 | — | $526 | $650 |
| Nov 5 | $512 | — | — | — |
| Nov 6 | $491 | — | — | — |

Best fare by day checked.

| Checked | Best fare | Route | Dates | Priced on |
|---|---:|---|---|---|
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

Last run used 8 searches · 86 of the 250-search monthly budget used this month (at most 8 a day) · SerpApi reports 157 left.

- DJT ⇄ Osaka/Kyoto, 14-day round trips: no prices returned (Google Flights Calendar hasn't returned any results for this query.).
