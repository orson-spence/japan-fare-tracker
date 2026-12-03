# Japan fare tracker

Every morning this checks Google Flights for the cheapest way to get to **Tokyo or Osaka/Kyoto** from **Los Angeles, New York JFK, Jacksonville and Brisbane**. It looks at **14–18-day trips leaving Oct 1 – Nov 15, 2027**, and it compares round trips with pairs of one-way tickets, including landing in one city and flying home from the other. All prices are in USD.

- Posts a price summary to your **Discord** server once a week (Monday morning), plus an alert whenever a home city's cheapest trip hits a new all-time low.
- Saves every day's prices in this repo and updates [DASHBOARD.md](DASHBOARD.md) with trend charts, the cheapest fare for each route, and full price tables.
- Stays inside **250 SerpApi searches a month**, which is the free plan.

It runs on GitHub Actions, so your computer doesn't need to be on. It needs Python 3.11+ and no extra packages.

## What gets priced

Kyoto has no airport of its own; it's served by Osaka's Kansai airport (KIX). So the two destinations are **Tokyo** (Google's city ID covers both Narita and Haneda) and **Osaka/Kyoto** (KIX).

For each home city there are six [SerpApi Google Flights Calendar](https://serpapi.com/google-flights-calendar-api) searches. Each one returns a price for every date in the window:

| Search | What it gives |
|---|---|
| Round trip to Tokyo, round trip to Osaka/Kyoto | Price per departure date for one trip length (rotates 14 → 18) |
| One-way to Tokyo, one-way to Osaka/Kyoto | Price per date for the flight out |
| One-way home from Tokyo, one-way home from Osaka/Kyoto | Price per date for the flight home |

The tracker combines them into every way to make the trip, for every 14–18-day length:

- **Round trip, Tokyo** or **Round trip, Osaka/Kyoto**: one round-trip ticket, or two one-ways if that's cheaper.
- **Into Tokyo, home from Osaka/Kyoto** (or the reverse): two one-way tickets.

It then picks the cheapest. The dashboard lists the best price for each of those four routes.

## How often prices update

Four home cities × six searches = **24 searches** to re-price everything. The tracker runs **8 a day**, so **every fare is re-priced every 3 days**, and every home city gets fresh prices every day. The best fare on any day uses the latest price of everything, as long as it's no more than 3 days old.

Google only prices flights about 331 days ahead, and a search that reaches past that returns nothing. So each search is trimmed to end inside the limit (`horizon_days = 330`), and later dates fill in by themselves. Early-October trips are priced from the start, and everything through Nov 15 is covered from early January 2027.

## Search budget: 250 a month

- **Price checks:** 8 a day, at most 248 in any month.
- **Hard cap:** never more than **8 searches in a day** (250 ÷ 31), counting manual re-runs. So no month can go over 250, whenever SerpApi's month starts.
- **SerpApi check:** before each run the tracker asks SerpApi how many searches are left (a free call) and stops before running out.
- **Airline lookups:** looking up the airline and stops for an alerted fare costs one search per ticket. Price checks use all 8 searches on most days, so these lookups only happen on days with searches to spare.

To re-price everything daily, upgrade to SerpApi's $25 Starter plan (1,000 searches) and set `searches_per_month = 1000` and `searches_per_day = 24`. `python -m fare_tracker plan` shows whether a change fits.

## Setup

Already done if you followed the setup in chat. For reference:

```bash
gh repo create japan-fare-tracker --private --source=. --push
gh secret set SERPAPI_API_KEY        # your SerpApi key
gh secret set DISCORD_WEBHOOK_URL    # Server Settings → Integrations → Webhooks → Copy Webhook URL
gh workflow run track.yml            # first check; after that it runs every morning
```

## What lands in Discord

- **Weekly summary (Monday morning):** one line per home city with the best fare, the change over the past week, the route (for example "into Tokyo, home from Osaka/Kyoto"), the dates and a sparkline. It posts *silently*, so it doesn't buzz anyone's phone. Set `summary_day` to another weekday, `"daily"`, or `"never"`.
- **First few days:** a line may say "still collecting prices" for up to 3 days, until each kind of fare has been priced once.
- **New-low alerts 🔔:** posted with a normal notification, on any day, when a home city's cheapest way to get to Japan and back (any date, trip length or route) drops below the lowest it has ever been. It doesn't repeat while the fare stays at that low. Only days with a full 3-day cycle of prices count, so nothing alerts until every kind of fare has been priced.
- **Problems:** a run that hits errors (for example, out of searches) also posts, silently, so a broken tracker doesn't go unnoticed.
- **Dashboard link:** each message links to the dashboard. Friends need access to open it: add them as collaborators, or make the repo public (the key and webhook are GitHub secrets, so nothing secret is in the repo).

## Reading the dashboard

- **Summary table:** each home city's best fare now, its route and dates, the change since the last check, the lowest fare seen, and a sparkline.
- **Trend chart:** the cheapest way to go on each day. A falling line means fares are getting cheaper.
- **Price by departure date:** the cheapest route and trip length for each departure date. Gaps are dates that aren't on sale yet.
- **Cheapest by route:** the best price for each of the four routes. For two one-way tickets it shows both prices and dates.
- **Table view** (expand it): best fare per departure date, one-way prices by date for every city and direction, and the daily history.
- **Footer:** how much of the month's search budget has been used.

## Settings (`config.toml`)

| Setting | What it does |
|---|---|
| `depart_from`, `depart_to` | The departure window |
| `return_by` | Drop trips that return after a date |
| `trip_lengths` | Trip lengths in days (default 14–18) |
| `round_trips`, `one_ways` | What to price. Turning one off frees searches and makes refreshes faster |
| `searches_per_day` | Price checks per day (8 re-prices everything every 3 days) |
| `horizon_days` | How far ahead searches reach (330, just inside Google's ~331-day limit) |
| `searches_per_month` | The search budget the tracker enforces (250) |
| `currency`, `country` | Brisbane uses `country = "au"`, so its fares are what an Australian buyer pays, shown in USD |
| `summary_day` | Day the price summary posts (`"monday"`), or `"daily"` / `"never"` |
| `adults` (per city) | Price several travelers flying together from one city |
| `[[destinations]]` | Tokyo (`/m/07dfk`) and Osaka/Kyoto (`KIX`). One airport code or Google location ID each |

## Run it locally

```bash
export SERPAPI_API_KEY=your-key DISCORD_WEBHOOK_URL=your-webhook-url
python -m fare_tracker run --no-notify   # check now, update the dashboard, print the summary
python -m fare_tracker plan              # today's searches and whether the budget fits
python -m fare_tracker render            # rebuild the dashboard from saved data (no searches)
python -m fare_tracker test-notify       # post a test message to Discord
python -m fare_tracker demo              # sample dashboard from simulated prices (no key needed)
python -m pytest                         # tests (pip install pytest)
```

Running locally uses searches from the same budget. The daily cap only sees runs logged in this folder's `data/runs.csv`, so `git pull` first.

## Good to know

- **Booking an open-jaw trip:** two one-way tickets are what the tracker prices. When you're ready to book "into Tokyo, home from Osaka", also price it as one **multi-city** ticket on Google Flights. On full-service airlines that can cost less than two one-ways.
- **Round trips vs one-ways:** on some airlines two one-way tickets cost more than a round trip, especially from Jacksonville and Brisbane. That's why both are compared.
- **Fares are per person, for 1 adult.** Seats at the lowest fare can run out. If several people will book together from one city, set `adults` for that city.
- **Check the itinerary before booking.** Open the dates in Google Flights to see the actual flights, then book with the airline or a seller it lists.
- **Empty searches explain themselves.** If SerpApi returns no prices, the run says why in the Discord summary and the dashboard footer.
- **If GitHub pauses the schedule** (it can for inactive repos), re-enable it from the Actions tab.
- **Other channels:** the code also supports ntfy phone push (`NTFY_TOPIC`) and email (`SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `EMAIL_TO`). Add those secrets and pass them in the workflow's `env:` block.
