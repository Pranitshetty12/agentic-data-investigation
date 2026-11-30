from investigate.analysis import data_health, segment_change


def investigate(conn, before, after):
    health = {"before": data_health(conn, *before), "after": data_health(conn, *after)}
    issues = [f"{period}: {count} {name}" for period, h in health.items() for name, count in h.items() if count]
    changes = segment_change(conn, before, after)
    report = {
        "total_change": sum(c for _, c in changes),
        "data_issues": issues,
        "segment_changes": changes,
        "unverified": [],
        "needs_review": bool(issues),
    }
    if issues:
        report["unverified"].append("The change may come from the data issues, so no segment is named as the cause.")
    elif changes and changes[0][1]:
        report["unverified"].append(f"Segment {changes[0][0]} changed most. The reason is not known from this data.")
    return report
