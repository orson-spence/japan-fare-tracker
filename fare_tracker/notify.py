"""Weekly price summary and new-low alerts, sent to whichever channels have settings in the environment.

- ntfy (phone push): NTFY_TOPIC, optional NTFY_SERVER and NTFY_TOKEN
- Discord: DISCORD_WEBHOOK_URL
- Email: SMTP_HOST, SMTP_PORT (default 587), SMTP_USERNAME, SMTP_PASSWORD, EMAIL_TO, optional EMAIL_FROM
"""

from __future__ import annotations

import json
import smtplib
import ssl
import urllib.request
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, timedelta
from email.message import EmailMessage
from typing import Protocol

from .analysis import Alert, OriginView, Report
from .dashboard import alert_text, flight_text, legs_text
from .fmt import date_span, money, short_date, sparkline
from .store import DetailRecord, FareKey

USER_AGENT = "japan-fare-tracker/1.0"
TREND_POINTS = 10
DISCORD_SUPPRESS_EMBEDS = 1 << 2
DISCORD_SUPPRESS_NOTIFICATIONS = 1 << 12


@dataclass(frozen=True)
class Message:
    title: str
    body: str  # plain text: ntfy, email
    markdown: str  # Discord and the GitHub job summary
    urgent: bool
    url: str | None = None


def build_message(
    report: Report,
    details: Mapping[FareKey, DetailRecord],
    errors: Sequence[str],
    url: str | None,
    *,
    notes: Sequence[str] = (),
    summary: bool = True,
    weekly: bool = False,
) -> Message:
    """The day's post. ``summary`` adds every home city's current best fare (``weekly`` shows the
    change over the past week instead of since the previous check); without it the post carries
    only the alerts and problems."""
    origin_lines = [_origin_line(view, report, weekly=weekly) for view in report.origins] if summary else []
    plain_alerts = [_plain_alert(alert, details) for alert in report.alerts]
    md_alerts = [alert_text(alert, details) for alert in report.alerts]

    if report.alerts:
        first = report.alerts[0]
        title = (
            f"Japan fares: {first.origin.code} {money(first.itinerary.price, first.origin.currency)}, "
            f"{first.reasons[0]}"
        )
        if len(report.alerts) > 1:
            title += f" (+{len(report.alerts) - 1} more)"
    elif errors and not report.has_data:
        title = "Japan fares: today's check failed"
    elif summary:
        title = _summary_title(report, weekly)
    else:
        title = "Japan fares: problems with today's check"

    body = list(origin_lines)
    # Discord: an alert post starts straight with its 🔔 lines (the title is only for push and
    # email); on summary day the summary keeps its own heading above them.
    if not report.alerts:
        md = [f"**{title}**"]
    elif summary:
        md = [f"**{_summary_title(report, weekly)}**"]
    else:
        md = []
    md += [f"- {line}" for line in _md_origin_lines(origin_lines, report)]
    if plain_alerts:
        body += ["", *(f"🔔 {line}" for line in plain_alerts)]
        md += ["", *(f"🔔 {line}" for line in md_alerts)]
    if errors:
        body += ["", f"⚠️ {len(errors)} problem{'s' if len(errors) != 1 else ''}:", *errors]
        md += ["", "⚠️ **Problems:**", *(f"- {e}" for e in errors)]
    if notes:
        body += ["", *notes]
        md += ["", *(f"*{note}*" for note in notes)]
    if url:
        body += ["", f"Dashboard: {url}"]
        md += ["", f"[Open the dashboard]({url})"]
    for lines in (body, md):
        while lines and lines[0] == "":
            lines.pop(0)
    return Message(title, "\n".join(body), "\n".join(md), urgent=bool(report.alerts), url=url)


def _summary_title(report: Report, weekly: bool) -> str:
    if weekly:
        return f"Japan fares, weekly summary {short_date(report.today)}"
    return f"Japan fares, {report.today:%a} {short_date(report.today)}"


def _origin_line(view: OriginView, report: Report, *, weekly: bool = False) -> str:
    best = view.best
    if best is None:
        return f"{view.origin.code}: {report.waiting_text(view)}"
    currency = view.origin.currency
    parts = [f"{view.origin.code} {money(best.price, currency)}"]
    change, since = view.change, ""
    if weekly:
        change, since = _change_this_week(view, report.today), " this week"
    if change:
        parts[0] += f" {'▼' if change < 0 else '▲'}{money(abs(change), currency)}{since}"
    parts.append(best.route)
    parts.append(f"{date_span(best.depart, best.back)} ({best.trip_days}d)")
    if best.first_checked != report.today:
        parts.append(f"priced {short_date(best.first_checked)}")
    if len(view.trend) > 1:
        parts.append(sparkline([point.fare.price for point in view.trend[-TREND_POINTS:]]))
    return " · ".join(parts)


def _change_this_week(view: OriginView, today: date) -> int | None:
    """Best fare now versus the best known a week ago (or the oldest day, if less than a week)."""
    if view.best is None:
        return None
    week_ago = today - timedelta(days=7)
    before = [point for point in view.trend if point.day < today]
    if not before:
        return None
    reference = next((p for p in reversed(before) if p.day <= week_ago), before[0])
    return view.best.price - reference.fare.price


def _md_origin_lines(origin_lines: Sequence[str], report: Report) -> list[str]:
    lines = []
    for view, line in zip(report.origins, origin_lines):
        code = view.origin.code
        lines.append(f"**{code}**{line[len(code) :]}" if line.startswith(code) else line)
    return lines


def _plain_alert(alert: Alert, details: Mapping[FareKey, DetailRecord]) -> str:
    fare = alert.itinerary
    dates = f"{date_span(fare.depart, fare.back)} ({fare.trip_days}d; {legs_text(fare)})"
    text = (
        f"{alert.origin.code} {money(fare.price, fare.currency)}, {fare.route}, {dates}: "
        f"{alert.summary.lower()}."
    )
    for leg in fare.legs:
        record = details.get(leg.fare_key)
        if record is not None:
            text += f" {flight_text(record, fare.currency)}"
    return text


# --- channels ---------------------------------------------------------------------

Post = Callable[[str, bytes, dict[str, str]], None]


def http_post(url: str, body: bytes, headers: dict[str, str]) -> None:
    request = urllib.request.Request(
        url, data=body, headers={"User-Agent": USER_AGENT, **headers}, method="POST"
    )
    with urllib.request.urlopen(request, timeout=30):
        pass  # urlopen raises HTTPError for 4xx/5xx


class Channel(Protocol):
    name: str

    def send(self, message: Message) -> None: ...


@dataclass
class NtfyChannel:
    topic: str
    server: str = "https://ntfy.sh"
    token: str | None = None
    post: Post = field(default=http_post, repr=False)
    name: str = "ntfy"

    def send(self, message: Message) -> None:
        payload: dict[str, object] = {
            "topic": self.topic,
            "title": message.title,
            "message": _truncate(message.body, 3900),
            "priority": 4 if message.urgent else 3,
            "tags": ["rotating_light"] if message.urgent else ["airplane"],
        }
        if message.url:
            payload["click"] = message.url
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        self.post(self.server.rstrip("/"), json.dumps(payload).encode("utf-8"), headers)


@dataclass
class DiscordChannel:
    webhook_url: str
    post: Post = field(default=http_post, repr=False)
    name: str = "discord"

    def send(self, message: Message) -> None:
        if not self.webhook_url.startswith("https://") or "/api/webhooks/" not in self.webhook_url:
            raise ValueError(
                "DISCORD_WEBHOOK_URL isn't a Discord webhook URL; it should start with "
                "https://discord.com/api/webhooks/"
            )
        # No link previews; the price summary posts silently so it doesn't buzz everyone's
        # phone, while alerts notify as usual.
        flags = DISCORD_SUPPRESS_EMBEDS | (0 if message.urgent else DISCORD_SUPPRESS_NOTIFICATIONS)
        payload = {
            "username": "Japan fare tracker",
            "content": _truncate(message.markdown, 1990),
            "allowed_mentions": {"parse": []},
            "flags": flags,
        }
        self.post(self.webhook_url, json.dumps(payload).encode("utf-8"), {"Content-Type": "application/json"})


@dataclass
class EmailChannel:
    host: str
    port: int
    username: str
    password: str
    sender: str
    recipients: tuple[str, ...]
    name: str = "email"

    def send(self, message: Message) -> None:
        email = EmailMessage()
        email["Subject"] = message.title
        email["From"] = self.sender
        email["To"] = ", ".join(self.recipients)
        email.set_content(message.body)
        context = ssl.create_default_context()
        if self.port == 465:
            with smtplib.SMTP_SSL(self.host, self.port, context=context, timeout=30) as smtp:
                self._deliver(smtp, email)
        else:
            with smtplib.SMTP(self.host, self.port, timeout=30) as smtp:
                smtp.starttls(context=context)
                self._deliver(smtp, email)

    def _deliver(self, smtp: smtplib.SMTP, email: EmailMessage) -> None:
        if self.username:
            smtp.login(self.username, self.password)
        smtp.send_message(email)


def channels_from_env(env: Mapping[str, str]) -> list[Channel]:
    """Build channels from environment variables. Unset GitHub secrets arrive as empty strings."""

    def get(name: str) -> str:
        return (env.get(name) or "").strip()

    channels: list[Channel] = []
    if get("NTFY_TOPIC"):
        channels.append(
            NtfyChannel(get("NTFY_TOPIC"), get("NTFY_SERVER") or "https://ntfy.sh", get("NTFY_TOKEN") or None)
        )
    if get("DISCORD_WEBHOOK_URL"):
        channels.append(DiscordChannel(get("DISCORD_WEBHOOK_URL")))
    if get("SMTP_HOST") and get("EMAIL_TO"):
        username = get("SMTP_USERNAME")
        channels.append(
            EmailChannel(
                host=get("SMTP_HOST"),
                port=int(get("SMTP_PORT") or 587),
                username=username,
                password=get("SMTP_PASSWORD"),
                sender=get("EMAIL_FROM") or username,
                recipients=tuple(a.strip() for a in get("EMAIL_TO").split(",") if a.strip()),
            )
        )
    return channels


def send_all(channels: Sequence[Channel], message: Message) -> list[str]:
    """Send to every channel; return a description of each failure (never raises)."""
    failures = []
    for channel in channels:
        try:
            channel.send(message)
        except Exception as exc:  # noqa: BLE001 - one broken channel shouldn't stop the others
            failures.append(f"{channel.name}: {type(exc).__name__}: {exc}")
    return failures


def _truncate(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"
