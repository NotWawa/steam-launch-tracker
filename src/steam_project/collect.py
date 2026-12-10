"""Hourly Steam player-count collector.

Fetches every game in config/games.csv, stamps each pull in UTC, logs every attempt,
and records player counts for successful pulls. Rules live in handle_result().
"""
import csv
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
GAMES_CSV = ROOT / "config" / "games.csv"
RAW_DIR = ROOT / "data" / "raw"
PLAYER_COUNTS_CSV = RAW_DIR / "player_counts.csv"
PULL_LOG_CSV = RAW_DIR / "pull_log.csv"

API_URL = "https://api.steampowered.com/ISteamUserStats/GetNumberOfCurrentPlayers/v1/"
TIMEOUT_SECONDS = 10
PAUSE_BETWEEN_CALLS = 0.25  # seconds; be polite, Steam doesn't publish a limit

PLAYER_COUNT_FIELDS = ["fetched_at_utc", "app_id", "player_count"]
PULL_LOG_FIELDS = ["fetched_at_utc", "app_id", "http_status", "steam_result", "error"]


def utc_now() -> str:
    """UTC time, ISO 8601, to the second. Steam doesn't timestamp its answers, so we do."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_games() -> list[dict]:
    with open(GAMES_CSV, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def append_row(path: Path, fieldnames: list[str], row: dict) -> None:
    """Append-only: never rewrite old rows. Writes the header if the file is new."""
    path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        if is_new:
            writer.writeheader()
        writer.writerow(row)


def pull(app_id: str) -> dict:
    """One request for one game. Never raises; always returns the facts of what happened.

    http_status is None when no HTTP answer came back (timeout, connection error).
    502/503 pages may not be JSON, so a bad body is recorded, not crashed on.
    """
    result = {
        "fetched_at_utc": utc_now(),  # stamped at request time, on every pull
        "app_id": app_id,
        "http_status": None,
        "steam_result": None,
        "player_count": None,
        "error": None,
    }
    try:
        resp = requests.get(API_URL, params={"appid": app_id}, timeout=TIMEOUT_SECONDS)
    except requests.RequestException as exc:
        result["error"] = type(exc).__name__
        return result

    result["http_status"] = resp.status_code
    try:
        body = resp.json().get("response", {})
    except ValueError:
        result["error"] = "invalid_json"
        return result

    result["steam_result"] = body.get("result")
    result["player_count"] = body.get("player_count")
    return result


def handle_result(result: dict) -> None:
    """Decide what each outcome does. Every attempt is logged to pull_log.csv, so each
    hour for each game can be reconstructed later (404 vs Steam down vs run never happened).

    `result` has: fetched_at_utc, app_id, http_status, steam_result, player_count, error.
    """
    append_row(PULL_LOG_CSV, PULL_LOG_FIELDS, result)

    # Phase 0 rule set (revisit and refine in Phase 1):
    #   200 + steam_result == 1 -> measurement: write to player_counts (0 stays 0)
    #   404 (steam_result 42)   -> no data, NOT zero: log only. A later 404 -> 200
    #                              flip in pull_log.csv marks the game's release.
    #   502 / 503               -> Steam-side outage: log only
    #   anything else           -> 429, timeouts, invalid_json, ...: log only
    if result["http_status"] == 200 and result["steam_result"] == 1:
        append_row(PLAYER_COUNTS_CSV, PLAYER_COUNT_FIELDS, result)


def main() -> None:
    for game in load_games():
        result = pull(game["app_id"])
        handle_result(result)
        time.sleep(PAUSE_BETWEEN_CALLS)


if __name__ == "__main__":
    main()
