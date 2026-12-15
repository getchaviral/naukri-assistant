from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Iterator
from urllib.parse import urlparse


DB_PATH = Path(os.environ.get("NAUKRI_DB_PATH", Path(__file__).with_name("jobs.sqlite3")))
STATUSES = ("found", "applied", "skipped", "failed")
DAILY_APPLICATION_LIMIT = 50


class DailyLimitReached(Exception):
    pass


@contextmanager
def _connect() -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def init_db() -> None:
    with _connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                company TEXT NOT NULL,
                url TEXT NOT NULL UNIQUE,
                date TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('found', 'applied', 'skipped', 'failed')),
                applied_at TEXT
            )
            """
        )


def _is_naukri_url(url: str) -> bool:
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    return parsed.scheme == "https" and (host == "naukri.com" or host.endswith(".naukri.com"))


def _applications_today(connection: sqlite3.Connection) -> int:
    return connection.execute(
        "SELECT COUNT(*) FROM jobs WHERE applied_at IS NOT NULL AND substr(applied_at, 1, 10) = ?",
        (date.today().isoformat(),),
    ).fetchone()[0]


def add_job(title: str, company: str, url: str, status: str = "found") -> bool:
    title = title.strip()
    company = company.strip()
    url = url.strip()
    if not title or not company:
        raise ValueError("Job title and company are required.")
    if not _is_naukri_url(url):
        raise ValueError("Enter a secure Naukri job URL.")
    if status not in STATUSES:
        raise ValueError("Invalid job status.")

    with _connect() as connection:
        connection.execute("BEGIN IMMEDIATE")
        if connection.execute("SELECT 1 FROM jobs WHERE url = ?", (url,)).fetchone():
            return False
        applied_at = None
        if status == "applied":
            if _applications_today(connection) >= DAILY_APPLICATION_LIMIT:
                raise DailyLimitReached(
                    f"The daily limit of {DAILY_APPLICATION_LIMIT} successful applications has been reached."
                )
            applied_at = datetime.now().astimezone().isoformat(timespec="seconds")
        connection.execute(
            "INSERT INTO jobs (title, company, url, date, status, applied_at) VALUES (?, ?, ?, ?, ?, ?)",
            (title, company, url, date.today().isoformat(), status, applied_at),
        )
        return True


def get_jobs() -> list[sqlite3.Row]:
    with _connect() as connection:
        return connection.execute(
            "SELECT id, title, company, url, date, status, applied_at FROM jobs ORDER BY date DESC, id DESC"
        ).fetchall()


def get_counts() -> dict[str, int]:
    counts = {status: 0 for status in STATUSES}
    today = date.today().isoformat()
    with _connect() as connection:
        for row in connection.execute("SELECT status, COUNT(*) AS count FROM jobs GROUP BY status"):
            counts[row["status"]] = row["count"]
        counts["applied_today"] = _applications_today(connection)
        counts["jobs_added_today"] = connection.execute(
            "SELECT COUNT(*) FROM jobs WHERE date = ?", (today,)
        ).fetchone()[0]
    return counts


def update_status(job_id: int, status: str) -> None:
    if status not in STATUSES:
        raise ValueError("Invalid job status.")

    with _connect() as connection:
        connection.execute("BEGIN IMMEDIATE")
        job = connection.execute("SELECT status FROM jobs WHERE id = ?", (job_id,)).fetchone()
        if job is None:
            raise ValueError("Job no longer exists.")
        if job["status"] == "applied":
            raise ValueError("A successfully applied job cannot be changed.")
        if status == "applied":
            if _applications_today(connection) >= DAILY_APPLICATION_LIMIT:
                raise DailyLimitReached(
                    f"The daily limit of {DAILY_APPLICATION_LIMIT} successful applications has been reached."
                )
            connection.execute(
                "UPDATE jobs SET status = 'applied', applied_at = ? WHERE id = ?",
                (datetime.now().astimezone().isoformat(timespec="seconds"), job_id),
            )
        else:
            connection.execute("UPDATE jobs SET status = ? WHERE id = ?", (status, job_id))
