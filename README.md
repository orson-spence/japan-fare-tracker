# Japan fare tracker

Every morning this checks Google Flights for the cheapest round trips to Japan from **Los Angeles, New York JFK, Jacksonville and Brisbane**. It looks at **14–18-day trips leaving Oct 1 – Nov 15, 2027**, to any airport in Japan: Tokyo (Narita, Haneda), Osaka, Nagoya, Fukuoka, Sapporo, Okinawa and the rest. All prices are in USD.

- Posts a summary to your **Discord** server every morning, plus an alert when a fare hits a new low or drops sharply.
- Saves every day's prices in this repo and updates [DASHBOARD.md](DASHBOARD.md) with trend charts and full price tables.
- Stays inside **250 SerpApi searches a month**, which is the free plan.

It runs on GitHub Actions, so your computer doesn't need to be on. It needs Python 3.11+ and no extra packages.

## How it works

For each city, one [SerpApi Google Flights Calendar](https://serpapi.com/google-flights-calendar-api) search returns the round-trip price for **every departure date in the window**. Each search covers one trip length and all of Japan at once, using Google's location ID for the country (`/m/03_3d`). The calendar takes only one destination per search, so a list of airports doesn't work. The results go into `data/calendar/<date>.csv`. Then the dashboard and `charts/*.svg` are rebuilt, the workflow commits them, and the summary is posted to Discord.

Each city gets one trip length a day, cycling 14 → 18. Every length is re-priced every 5 days. The best fare across all lengths is still updated daily.

**Google only prices about 331 days ahead.** A search that reaches even one day past that returns nothing. So each search is trimmed to end inside the limit (`horizon_days = 330`), and the window fills in by itself: early-October departures are priced from day one, and every departure through Nov 15 is covered from early January 2027.

## Search budget: 250 a month

- **Daily checks:** one calendar search per city per day, about 120 a month.
- **Alert lookups:** one extra search per alerted fare to look up the airline and stops.
- **Hard cap:** never more than **8 searches in a day** (250 ÷ 31), counting manual re-runs. Daily checks come first; lookups get whatever is left of the day's 8. So no month can go over 250, whenever SerpApi's month starts.
- **Typical month:** about 120–150. A simulated month with alerts on half the days used 151.
- **SerpApi check:** before each run the tracker asks SerpApi how many searches are left (a free call) and stops before running out.

On the $25 Starter plan (1,000 a month), set `searches_per_month = 1000` and `lengths_per_day = 5` to re-price every trip length every day. `python -m fare_tracker plan` shows whether a change fits.

## Setup (about 10 minutes)

**1. Get a SerpApi key.** Sign up at [serpapi.com](https://serpapi.com). The free plan doesn't need a card. Copy your API key from the dashboard.

**2. Copy your Discord webhook URL.** Use the webhook you already set up for the server: **Server Settings → Integrations → Webhooks → (your webhook) → Copy Webhook URL**. It posts to that webhook's channel. Anyone with the URL can post there, so keep it in a secret, not in a file.

**3. Create the repo and add both secrets** (with the [GitHub CLI](https://cli.github.com)):

```bash
cd japan-fare-tracker
git init -b main && git add . && git commit -m "Japan fare tracker"
gh repo create japan-fare-tracker --private --source=. --push

gh secret set SERPAPI_API_KEY        # paste the key when asked
gh secret set DISCORD_WEBHOOK_URL    # paste the webhook URL when asked
```

No CLI? Create a private repo on github.com and push this folder to it. Then add the two secrets under **Settings → Secrets and variables → Actions**.

**4. Run it once:** `gh workflow run track.yml`, or **Actions → Track Japan fares → Run workflow**. About a minute later the first summary appears in Discord and DASHBOARD.md shows the first prices. After that it runs every morning around 6:30 a.m. Pacific.

## What lands in Discord

- **Every morning:** one line per city with the best fare, the change since the last check, the dates and trip length, and a sparkline. It posts *silently*, so it doesn't buzz anyone's phone.
- **Alerts 🔔:** posted with a normal notification when a city's best fare is the **lowest seen yet** (at least 2% under the old low, after 3 days of history), **drops 8% or more**, or goes **under your target**. Set a target with `target = 750` under that city in `config.toml`. Alerts include the airline, stops, arrival airport and Google's low/typical/high rating.
- **New dates vs. price drops:** while the window is still filling in, a cheaper fare is often just a date that went on sale since the last check. Those alerts say "on a date that just went on sale" instead of reporting a price drop.
- **Alerts only:** set `notify = "alerts"` if the group would rather see only the alerts.
- **Dashboard link:** each message links to the dashboard. Friends need access to open it. Either add them as collaborators, or make the repo public; the key and webhook are GitHub secrets, so nothing secret is in the repo.

## Reading the dashboard

- **Summary table:** each city's best fare right now, its dates and trip length, the change since the last check, the lowest fare seen, and a sparkline. When a fare comes from an earlier day's check, it says "checked Dec 3".
- **Trend chart:** the best fare known on each day. A falling line means fares are getting cheaper.
- **Price by departure date:** which departure dates are cheapest right now. Gaps are dates that aren't on sale yet.
- **Table view** (expand it): every price by departure date and trip length, plus the daily history.
- **Footer:** how much of the month's search budget has been used.

## Settings (`config.toml`)

| Setting | What it does |
|---|---|
| `depart_from`, `depart_to` | The departure window |
| `return_by` | Drop trips that return after a date |
| `trip_lengths` | Trip lengths in days (default 14–18) |
| `lengths_per_day` | Lengths priced per city per day (1 fits the budget) |
| `currency` | Currency for every fare (USD) |
| `country` | Which country's Google Flights to price from. Brisbane uses `au`, so its fares are what an Australian buyer pays, still shown in USD |
| `horizon_days` | How far ahead searches reach (330, just inside Google's ~331-day limit) |
| `searches_per_month` | The search budget the tracker enforces (250) |
| `target` (per city) | Price that triggers an alert |
| `adults` (per city) | Price several travelers flying together from one city |
| `[[destinations]]` | One destination per search: Japan (`/m/03_3d`) by default. Add cities to compare them, e.g. Tokyo `/m/07dfk` or Osaka `KIX` (multiplies searches) |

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

Running locally uses searches from the same budget. The daily cap only sees runs logged in this folder's `data/runs.csv`, so pull first if the workflow has been running.

## Good to know

- **Late dates fill in over time.** Google's calendar prices trips up to about 331 days ahead, so November departures appear over December and the whole window is covered by early January. The dashboard's departure-date chart shows the gaps until then.
- **Empty searches explain themselves.** If SerpApi returns no prices, the run says why in the Discord summary and the dashboard footer.
- **Fares are per person, for 1 adult.** Seats at the lowest fare can run out. If several people will book together from one city, set `adults` for that city.
- **Check the itinerary before booking.** The calendar finds the cheapest dates. Open the dates in Google Flights to see the actual flights, then book with the airline or a seller it lists.
- **If GitHub pauses the schedule** (it can for inactive repos), re-enable it from the Actions tab.
- **Other channels:** the code also supports ntfy phone push (`NTFY_TOPIC`) and email (`SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `EMAIL_TO`). To use them, add those secrets and pass them in the workflow's `env:` block.
