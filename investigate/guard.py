"""Runs read-only SQL with row and time limits."""
import sqlite3
import time

ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}


class QueryRefused(Exception):
    pass


def run(conn, sql, params=(), max_rows=1000, max_seconds=2.0):
    deadline = time.monotonic() + max_seconds
    conn.set_authorizer(lambda action, *_: sqlite3.SQLITE_OK if action in ALLOWED else sqlite3.SQLITE_DENY)
    conn.set_progress_handler(lambda: int(time.monotonic() > deadline), 1000)
    try:
        rows = conn.execute(sql, params).fetchmany(max_rows + 1)
    except (sqlite3.Error, sqlite3.Warning) as e:
        raise QueryRefused(str(e)) from e
    finally:
        conn.set_authorizer(None)
        conn.set_progress_handler(None, 0)
    if len(rows) > max_rows:
        raise QueryRefused("too many rows")
    return rows
