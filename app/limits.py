"""Reserve a validated question before retrieval or synthesis."""
import os
import sqlite3
from contextlib import closing
from pathlib import Path


def reserve(session, now):
    recent = [t for t in session.get("request_history", []) if t > now - 3600]
    if sum(t > now - 60 for t in recent) >= 10:
        return "Please wait a minute before asking another question."
    try:
        if len(recent) >= int(os.getenv("SESSION_HOURLY_LIMIT", "20")):
            return "This session reached its hourly limit. Please try again later."
        cap = int(os.getenv("DAILY_QUESTION_LIMIT", "200"))
        path = Path(os.getenv("QUESTION_DB", "data/limits.sqlite3"))
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS usage(day INTEGER PRIMARY KEY, total INTEGER)")
            day = int(now // 86400)
            db.execute("INSERT OR IGNORE INTO usage VALUES (?, 0)", (day,))
            result = db.execute(
                "UPDATE usage SET total=total+1 WHERE day=? AND total<?", (day, cap)
            )
            if not result.rowcount:
                return "Today's question limit is reached. Please try again after midnight UTC."
    except (ValueError, OverflowError, OSError, sqlite3.Error):
        return "We can't check the question limit right now. Please try again later."
    session["request_history"] = recent + [now]
    return None
