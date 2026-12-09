# Japan fare tracker

Cheapest economy fares for 1 adult: 14–18-day trips leaving **Oct 1 – Nov 15, 2027**, to Tokyo or Osaka/Kyoto. It prices round trips and one-way flights out and home, so a trip can land in one city and leave from another. Each fare is re-priced every 3 days (8 searches a day). Prices are from Google Flights (via SerpApi). Updated Tue, Dec 8, 2026.

| From | Best fare now | Route | Dates | Since last check | Lowest seen | Trend |
|---|---:|---|---|---|---:|---|
| Los Angeles (LAX) | **$827** | Tokyo round trip | Oct 4 → 20 (16 days) · priced Dec 6 | no change | $827 | `███▁▁▁` |
| New York JFK (JFK) | **$840** | Tokyo round trip | Oct 3 → 19 (16 days) · priced Dec 6 | no change | $840 | `▄▄▄▄▄▄` |
| Jacksonville (JAX) | **$1,567** | Tokyo round trip | Oct 3 → 19 (16 days) · priced Dec 6 | no change | $1,567 | `▄▄▄▄▄▄` |
| Brisbane (BNE) | **$799** | into Osaka/Kyoto, home from Tokyo | Oct 4 → 18 (14 days) · priced Dec 7 | no change | $661 | `█▁▇▇▇▇` |

## Los Angeles (LAX)

![Cheapest fare from Los Angeles by day checked](charts/LAX-trend.svg)

![Price from Los Angeles by departure date](charts/LAX-dates.svg)

**Cheapest by route**

| Route | Best fare | Dates | Tickets |
|---|---:|---|---|
| Round trip, Tokyo | $827 | Oct 4 → 20 (16 days) | one round-trip ticket |
| Round trip, Osaka/Kyoto | $829 | Oct 3 → 19 (16 days) | one round-trip ticket |
| Into Tokyo, home from Osaka/Kyoto | $1,079 | Oct 3 → 17 (14 days) | $423 out Oct 3 + $656 home Oct 17 |
| Into Osaka/Kyoto, home from Tokyo | $909 | Oct 3 → 17 (14 days) | $423 out Oct 3 + $486 home Oct 17 |

<details>
<summary>Table view</summary>

Cheapest way to go for each departure date.

| Departs | Best fare | Back | Route |
|---|---:|---|---|
| Oct 1 | $961 | Oct 15 (14 days) | Tokyo, two one-ways |
| Oct 2 | $961 | Oct 16 (14 days) | Tokyo, two one-ways |
| Oct 3 | $829 | Oct 19 (16 days) | Osaka/Kyoto round trip |
| Oct 4 | $827 | Oct 20 (16 days) | Tokyo round trip |
| Oct 5 | $909 | Oct 19 (14 days) | into Osaka/Kyoto, home from Tokyo |
| Oct 6 | $909 | Oct 20 (14 days) | Tokyo, two one-ways |
| Oct 7 | $983 | Oct 21 (14 days) | Tokyo, two one-ways |
| Oct 8 | $961 | Oct 22 (14 days) | Tokyo, two one-ways |
| Oct 9 | $961 | Oct 23 (14 days) | Tokyo, two one-ways |
| Oct 10 | $878 | Oct 26 (16 days) | Tokyo round trip |
| Oct 11 | $827 | Oct 27 (16 days) | Tokyo round trip |
| Oct 12 | $974 | Oct 26 (14 days) | into Osaka/Kyoto, home from Tokyo |
| Oct 13 | $909 | Oct 27 (14 days) | Tokyo, two one-ways |
| Oct 14 | $983 | Oct 28 (14 days) | Tokyo, two one-ways |
| Oct 15 | $961 | Oct 29 (14 days) | Tokyo, two one-ways |
| Oct 16 | $961 | Oct 30 (14 days) | into Osaka/Kyoto, home from Tokyo |
| Oct 17 | $1,014 | Nov 2 (16 days) | Tokyo, two one-ways |
| Oct 18 | $1,014 | Nov 2 (15 days) | Tokyo, two one-ways |
| Oct 19 | $1,088 | Nov 2 (14 days) | Tokyo, two one-ways |
| Oct 20 | $1,214 | Nov 3 (14 days) | into Tokyo, home from Osaka/Kyoto |

One-way prices by flight date.

| Date | To Tokyo | To Osaka/Kyoto | Home from Tokyo | Home from Osaka/Kyoto |
|---|---:|---:|---:|---:|
| Oct 1 | $475 | $475 | — | — |
| Oct 2 | $475 | $475 | — | — |
| Oct 3 | $423 | $423 | — | — |
| Oct 4 | $423 | $423 | — | — |
| Oct 5 | $460 | $423 | — | — |
| Oct 6 | $423 | $423 | — | — |
| Oct 7 | $497 | $497 | — | — |
| Oct 8 | $475 | $475 | — | — |
| Oct 9 | $475 | $475 | — | — |
| Oct 10 | $423 | $423 | — | — |
| Oct 11 | $423 | $423 | — | — |
| Oct 12 | $490 | $488 | — | — |
| Oct 13 | $423 | $423 | — | — |
| Oct 14 | $497 | $497 | — | — |
| Oct 15 | $475 | $580 | $486 | $656 |
| Oct 16 | $499 | $475 | $486 | $656 |
| Oct 17 | $423 | $423 | $486 | $656 |
| Oct 18 | $423 | $423 | $486 | $656 |
| Oct 19 | $497 | $497 | $486 | $656 |
| Oct 20 | $497 | $497 | $486 | $656 |
| Oct 21 | $497 | $497 | $486 | $656 |
| Oct 22 | $534 | $557 | $486 | $656 |
| Oct 23 | $534 | $557 | $486 | $656 |
| Oct 24 | $534 | $557 | $486 | $656 |
| Oct 25 | $497 | $497 | $486 | $656 |
| Oct 26 | $497 | $497 | $486 | $656 |
| Oct 27 | $497 | $497 | $486 | $671 |
| Oct 28 | $534 | $497 | $486 | $671 |
| Oct 29 | $475 | $540 | $486 | $717 |
| Oct 30 | $534 | $557 | $486 | $717 |
| Oct 31 | $460 | $557 | $654 | $717 |
| Nov 1 | $490 | $488 | $614 | $717 |
| Nov 2 | $497 | $497 | $591 | $717 |
| Nov 3 | — | — | $739 | $717 |

Best fare by day checked.

| Checked | Best fare | Route | Dates | Priced on |
|---|---:|---|---|---|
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
| Round trip, Osaka/Kyoto | $989 | Oct 5 → 19 (14 days) | $417 out Oct 5 + $572 home Oct 19 |
| Into Tokyo, home from Osaka/Kyoto | $1,043 | Oct 3 → 17 (14 days) | $471 out Oct 3 + $572 home Oct 17 |
| Into Osaka/Kyoto, home from Tokyo | $951 | Oct 5 → 19 (14 days) | $417 out Oct 5 + $534 home Oct 19 |

<details>
<summary>Table view</summary>

Cheapest way to go for each departure date.

| Departs | Best fare | Back | Route |
|---|---:|---|---|
| Oct 1 | $1,044 | Oct 15 (14 days) | Tokyo, two one-ways |
| Oct 2 | $1,151 | Oct 16 (14 days) | Tokyo, two one-ways |
| Oct 3 | $840 | Oct 19 (16 days) | Tokyo round trip |
| Oct 4 | $1,075 | Oct 20 (16 days) | Tokyo round trip |
| Oct 5 | $840 | Oct 21 (16 days) | Tokyo round trip |
| Oct 6 | $1,212 | Oct 20 (14 days) | into Osaka/Kyoto, home from Tokyo |
| Oct 7 | $1,236 | Oct 21 (14 days) | into Osaka/Kyoto, home from Tokyo |
| Oct 8 | $1,196 | Oct 22 (14 days) | Tokyo, two one-ways |
| Oct 9 | $1,151 | Oct 23 (14 days) | Tokyo, two one-ways |
| Oct 10 | $840 | Oct 26 (16 days) | Tokyo round trip |
| Oct 11 | $1,114 | Oct 27 (16 days) | Tokyo round trip |
| Oct 12 | $840 | Oct 28 (16 days) | Tokyo round trip |
| Oct 13 | $1,136 | Oct 27 (14 days) | Tokyo, two one-ways |
| Oct 14 | $1,185 | Oct 28 (14 days) | Tokyo, two one-ways |
| Oct 15 | $1,044 | Oct 29 (14 days) | Tokyo, two one-ways |
| Oct 16 | $1,151 | Oct 30 (14 days) | Tokyo, two one-ways |
| Oct 17 | $1,005 | Oct 31 (14 days) | Tokyo, two one-ways |
| Oct 18 | $1,091 | Nov 1 (14 days) | Tokyo, two one-ways |
| Oct 19 | $1,005 | Nov 2 (14 days) | Tokyo, two one-ways |
| Oct 20 | $1,136 | Nov 3 (14 days) | Tokyo, two one-ways |

One-way prices by flight date.

| Date | To Tokyo | To Osaka/Kyoto | Home from Tokyo | Home from Osaka/Kyoto |
|---|---:|---:|---:|---:|
| Oct 1 | $510 | $617 | — | — |
| Oct 2 | $617 | $617 | — | — |
| Oct 3 | $471 | $501 | — | — |
| Oct 4 | $602 | $610 | — | — |
| Oct 5 | $471 | $417 | — | — |
| Oct 6 | $715 | $678 | — | — |
| Oct 7 | $728 | $702 | — | — |
| Oct 8 | $662 | $670 | — | — |
| Oct 9 | $617 | $617 | — | — |
| Oct 10 | $471 | $501 | — | — |
| Oct 11 | $602 | $610 | — | — |
| Oct 12 | $471 | $417 | — | — |
| Oct 13 | $602 | $610 | — | — |
| Oct 14 | $651 | $678 | — | — |
| Oct 15 | $510 | $670 | $534 | $572 |
| Oct 16 | $617 | $617 | $534 | $572 |
| Oct 17 | $471 | $501 | $534 | $572 |
| Oct 18 | $557 | $610 | $534 | $572 |
| Oct 19 | $471 | $501 | $534 | $572 |
| Oct 20 | $602 | $610 | $534 | $572 |
| Oct 21 | $651 | $678 | $534 | $572 |
| Oct 22 | $617 | $617 | $534 | $572 |
| Oct 23 | $617 | $617 | $534 | $572 |
| Oct 24 | $617 | $617 | $534 | $572 |
| Oct 25 | $557 | $610 | $534 | $667 |
| Oct 26 | $557 | $610 | $534 | $667 |
| Oct 27 | $557 | $610 | $534 | $815 |
| Oct 28 | $602 | $678 | $534 | $667 |
| Oct 29 | $510 | $617 | $534 | $815 |
| Oct 30 | $617 | $617 | $534 | $667 |
| Oct 31 | $471 | $501 | $534 | $859 |
| Nov 1 | $557 | $557 | $534 | $815 |
| Nov 2 | $471 | $837 | $534 | $820 |
| Nov 3 | — | — | $534 | $815 |

Best fare by day checked.

| Checked | Best fare | Route | Dates | Priced on |
|---|---:|---|---|---|
| Dec 8 | $840 | Tokyo round trip | Oct 3 → 19 (16 days) | Dec 6 |
| Dec 7 | $840 | Tokyo round trip | Oct 3 → 19 (16 days) | Dec 6 |
| Dec 6 | $840 | Tokyo round trip | Oct 3 → 18 (15 days) | Dec 3 |
| Dec 5 | $840 | Tokyo round trip | Oct 3 → 18 (15 days) | Dec 3 |
| Dec 4 | $840 | Tokyo round trip | Oct 3 → 18 (15 days) | Dec 3 |
| Dec 3 | $840 | Tokyo round trip | Oct 3 → 18 (15 days) | Dec 3 |

</details>

## Jacksonville (JAX)

![Cheapest fare from Jacksonville by day checked](charts/JAX-trend.svg)

![Price from Jacksonville by departure date](charts/JAX-dates.svg)

**Cheapest by route**

| Route | Best fare | Dates | Tickets |
|---|---:|---|---|
| Round trip, Tokyo | $1,567 | Oct 3 → 19 (16 days) | one round-trip ticket |
| Round trip, Osaka/Kyoto | $1,574 | Oct 3 → 19 (16 days) | one round-trip ticket |
| Into Tokyo, home from Osaka/Kyoto | $2,043 | Oct 2 → 19 (17 days) | $870 out Oct 2 + $1,173 home Oct 19 |
| Into Osaka/Kyoto, home from Tokyo | $2,001 | Oct 2 → 18 (16 days) | $870 out Oct 2 + $1,131 home Oct 18 |

<details>
<summary>Table view</summary>

Cheapest way to go for each departure date.

| Departs | Best fare | Back | Route |
|---|---:|---|---|
| Oct 1 | $1,667 | Oct 17 (16 days) | Tokyo round trip |
| Oct 2 | $1,617 | Oct 18 (16 days) | Tokyo round trip |
| Oct 3 | $1,567 | Oct 19 (16 days) | Tokyo round trip |
| Oct 4 | $1,567 | Oct 20 (16 days) | Tokyo round trip |
| Oct 5 | $1,567 | Oct 21 (16 days) | Tokyo round trip |
| Oct 6 | $1,567 | Oct 22 (16 days) | Tokyo round trip |
| Oct 7 | $1,667 | Oct 23 (16 days) | Tokyo round trip |
| Oct 8 | $1,667 | Oct 24 (16 days) | Tokyo round trip |
| Oct 9 | $1,617 | Oct 25 (16 days) | Tokyo round trip |
| Oct 10 | $1,567 | Oct 26 (16 days) | Tokyo round trip |
| Oct 11 | $1,567 | Oct 27 (16 days) | Tokyo round trip |
| Oct 12 | $1,567 | Oct 28 (16 days) | Tokyo round trip |
| Oct 13 | $1,567 | Oct 29 (16 days) | Tokyo round trip |
| Oct 14 | $1,667 | Oct 30 (16 days) | Tokyo round trip |
| Oct 15 | $1,667 | Oct 31 (16 days) | Tokyo round trip |
| Oct 16 | $1,617 | Nov 1 (16 days) | Tokyo round trip |
| Oct 17 | $2,001 | Nov 1 (15 days) | Tokyo, two one-ways |
| Oct 18 | $2,001 | Nov 1 (14 days) | Tokyo, two one-ways |
| Oct 19 | $2,001 | Nov 2 (14 days) | Tokyo, two one-ways |
| Oct 20 | $2,001 | Nov 3 (14 days) | Tokyo, two one-ways |

One-way prices by flight date.

| Date | To Tokyo | To Osaka/Kyoto | Home from Tokyo | Home from Osaka/Kyoto |
|---|---:|---:|---:|---:|
| Oct 1 | $912 | $912 | — | — |
| Oct 2 | $870 | $870 | — | — |
| Oct 3 | $870 | $870 | — | — |
| Oct 4 | $870 | $870 | — | — |
| Oct 5 | $870 | $870 | — | — |
| Oct 6 | $870 | $870 | — | — |
| Oct 7 | $912 | $912 | — | — |
| Oct 8 | $912 | $912 | — | — |
| Oct 9 | $870 | $870 | — | — |
| Oct 10 | $870 | $870 | — | — |
| Oct 11 | $870 | $870 | — | — |
| Oct 12 | $870 | $870 | — | — |
| Oct 13 | $870 | $870 | — | — |
| Oct 14 | $912 | $912 | — | — |
| Oct 15 | $912 | $912 | $1,131 | $1,173 |
| Oct 16 | $870 | $870 | $1,196 | $1,238 |
| Oct 17 | $870 | $870 | $1,196 | $1,238 |
| Oct 18 | $870 | $870 | $1,131 | $1,231 |
| Oct 19 | $870 | $870 | $1,131 | $1,173 |
| Oct 20 | $870 | $870 | $1,131 | $1,173 |
| Oct 21 | $912 | $912 | $1,131 | $1,173 |
| Oct 22 | $912 | $912 | $1,131 | $1,412 |
| Oct 23 | $870 | $870 | $1,196 | $1,306 |
| Oct 24 | $870 | $870 | $1,196 | $1,238 |
| Oct 25 | $870 | $870 | $1,131 | $1,173 |
| Oct 26 | $870 | $870 | $1,131 | $1,173 |
| Oct 27 | $870 | $870 | $1,131 | $1,173 |
| Oct 28 | $912 | $912 | $1,131 | $1,173 |
| Oct 29 | $912 | $1,148 | $1,131 | $1,173 |
| Oct 30 | $920 | $870 | $1,196 | $1,393 |
| Oct 31 | $907 | $907 | $1,196 | $1,393 |
| Nov 1 | $907 | $866 | $1,131 | $1,173 |
| Nov 2 | $907 | $866 | $1,131 | $1,173 |
| Nov 3 | — | — | $1,131 | $1,173 |

Best fare by day checked.

| Checked | Best fare | Route | Dates | Priced on |
|---|---:|---|---|---|
| Dec 8 | $1,567 | Tokyo round trip | Oct 3 → 19 (16 days) | Dec 6 |
| Dec 7 | $1,567 | Tokyo round trip | Oct 3 → 19 (16 days) | Dec 6 |
| Dec 6 | $1,567 | Tokyo round trip | Oct 3 → 19 (16 days) | Dec 6 |
| Dec 5 | $1,567 | Tokyo round trip | Oct 4 → 19 (15 days) | Dec 3 |
| Dec 4 | $1,567 | Tokyo round trip | Oct 4 → 19 (15 days) | Dec 3 |
| Dec 3 | $1,567 | Tokyo round trip | Oct 4 → 19 (15 days) | Dec 3 |

</details>

## Brisbane (BNE)

![Cheapest fare from Brisbane by day checked](charts/BNE-trend.svg)

![Price from Brisbane by departure date](charts/BNE-dates.svg)

**Cheapest by route**

| Route | Best fare | Dates | Tickets |
|---|---:|---|---|
| Round trip, Tokyo | $809 | Oct 1 → 17 (16 days) | one round-trip ticket |
| Round trip, Osaka/Kyoto | $802 | Oct 4 → 18 (14 days) | $288 out Oct 4 + $514 home Oct 18 |
| Into Tokyo, home from Osaka/Kyoto | $821 | Oct 4 → 18 (14 days) | $307 out Oct 4 + $514 home Oct 18 |
| Into Osaka/Kyoto, home from Tokyo | $799 | Oct 4 → 18 (14 days) | $288 out Oct 4 + $511 home Oct 18 |

<details>
<summary>Table view</summary>

Cheapest way to go for each departure date.

| Departs | Best fare | Back | Route |
|---|---:|---|---|
| Oct 1 | $809 | Oct 17 (16 days) | Tokyo round trip |
| Oct 2 | $809 | Oct 18 (16 days) | Tokyo round trip |
| Oct 3 | $811 | Oct 17 (14 days) | into Osaka/Kyoto, home from Tokyo |
| Oct 4 | $799 | Oct 18 (14 days) | into Osaka/Kyoto, home from Tokyo |
| Oct 5 | $809 | Oct 21 (16 days) | Tokyo round trip |
| Oct 6 | $871 | Oct 22 (16 days) | Tokyo round trip |
| Oct 7 | $809 | Oct 23 (16 days) | Tokyo round trip |
| Oct 8 | $809 | Oct 24 (16 days) | Tokyo round trip |
| Oct 9 | $812 | Oct 25 (16 days) | Osaka/Kyoto round trip |
| Oct 10 | $878 | Oct 26 (16 days) | Tokyo round trip |
| Oct 11 | $815 | Oct 27 (16 days) | Tokyo round trip |
| Oct 12 | $809 | Oct 28 (16 days) | Tokyo round trip |
| Oct 13 | $871 | Oct 29 (16 days) | Tokyo round trip |
| Oct 14 | $809 | Oct 30 (16 days) | Tokyo round trip |
| Oct 15 | $809 | Oct 31 (16 days) | Tokyo round trip |
| Oct 16 | $809 | Nov 1 (16 days) | Tokyo round trip |
| Oct 17 | $1,020 | Nov 3 (17 days) | Tokyo, two one-ways |
| Oct 18 | $1,020 | Nov 3 (16 days) | Tokyo, two one-ways |
| Oct 19 | $1,020 | Nov 3 (15 days) | Tokyo, two one-ways |
| Oct 20 | $1,063 | Nov 3 (14 days) | Tokyo, two one-ways |

One-way prices by flight date.

| Date | To Tokyo | To Osaka/Kyoto | Home from Tokyo | Home from Osaka/Kyoto |
|---|---:|---:|---:|---:|
| Oct 1 | $341 | $307 | — | — |
| Oct 2 | $352 | $318 | — | — |
| Oct 3 | $345 | $300 | — | — |
| Oct 4 | $307 | $288 | — | — |
| Oct 5 | $493 | $493 | — | — |
| Oct 6 | $536 | $536 | — | — |
| Oct 7 | $493 | $493 | — | — |
| Oct 8 | $493 | $493 | — | — |
| Oct 9 | $484 | $493 | — | — |
| Oct 10 | $536 | $536 | — | — |
| Oct 11 | $484 | $493 | — | — |
| Oct 12 | $493 | $493 | — | — |
| Oct 13 | $536 | $536 | — | — |
| Oct 14 | $493 | $493 | — | — |
| Oct 15 | $493 | $493 | $527 | $651 |
| Oct 16 | $493 | $493 | $543 | $651 |
| Oct 17 | $493 | $493 | $511 | $514 |
| Oct 18 | $493 | $493 | $511 | $514 |
| Oct 19 | $493 | $493 | $511 | $514 |
| Oct 20 | $536 | $536 | $511 | $514 |
| Oct 21 | $484 | $493 | $511 | $649 |
| Oct 22 | $493 | $493 | $511 | $574 |
| Oct 23 | $484 | $493 | $511 | $651 |
| Oct 24 | $493 | $493 | $511 | $593 |
| Oct 25 | $484 | $493 | $511 | $555 |
| Oct 26 | $493 | $493 | $511 | $555 |
| Oct 27 | $536 | $536 | $511 | $514 |
| Oct 28 | $484 | $493 | $511 | $514 |
| Oct 29 | $493 | $493 | $511 | $514 |
| Oct 30 | $493 | $493 | $543 | $555 |
| Oct 31 | $493 | $493 | $648 | $659 |
| Nov 1 | $514 | $514 | $603 | $651 |
| Nov 2 | $514 | $514 | $543 | $651 |
| Nov 3 | — | — | $527 | $530 |

Best fare by day checked.

| Checked | Best fare | Route | Dates | Priced on |
|---|---:|---|---|---|
| Dec 8 | $799 | into Osaka/Kyoto, home from Tokyo | Oct 4 → 18 (14 days) | Dec 7 |
| Dec 7 | $799 | into Osaka/Kyoto, home from Tokyo | Oct 4 → 18 (14 days) | Dec 5 |
| Dec 6 | $799 | into Osaka/Kyoto, home from Tokyo | Oct 1 → 17 (16 days) | Dec 4 |
| Dec 5 | $799 | into Osaka/Kyoto, home from Tokyo | Oct 1 → 17 (16 days) | Dec 4 |
| Dec 4 | $661 | into Osaka/Kyoto, home from Tokyo | Oct 1 → 16 (15 days) | Dec 2 |
| Dec 3 | $814 | Tokyo round trip | Oct 1 → 16 (15 days) | Dec 3 |

</details>

---

Last run used 8 searches · 64 of the 250-search monthly budget used this month (at most 8 a day) · SerpApi reports 179 left.
