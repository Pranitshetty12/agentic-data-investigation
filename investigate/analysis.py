"""Works on a table orders(order_id, day, segment, amount)."""
from investigate.guard import run


def data_health(conn, start, end):
    """Problems that could fake a change. The end day is not included."""
    total, unique, nulls = run(conn, "SELECT count(*), count(DISTINCT order_id), sum(amount IS NULL) FROM orders WHERE day >= ? AND day < ?", (start, end))[0]
    days = run(conn, "SELECT count(DISTINCT day) FROM orders WHERE day >= ? AND day < ?", (start, end))[0][0]
    expected = int(run(conn, "SELECT julianday(?) - julianday(?)", (end, start))[0][0])
    return {"duplicates": total - unique, "null_amounts": nulls or 0, "missing_days": expected - days}


def segment_change(conn, before, after):
    """Change in amount per segment between two (start, end) periods, largest first."""
    def totals(period):
        return dict(run(conn, "SELECT segment, sum(amount) FROM orders WHERE day >= ? AND day < ? GROUP BY segment", period))

    old, new = totals(before), totals(after)
    changes = [(s, (new.get(s) or 0) - (old.get(s) or 0)) for s in sorted(set(old) | set(new))]
    return sorted(changes, key=lambda c: -abs(c[1]))
