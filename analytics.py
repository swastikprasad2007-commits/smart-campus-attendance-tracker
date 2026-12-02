import math


def pearson_correlation(xs, ys):
    n = len(xs)
    if n < 2 or len(ys) != n:
        return 0.0
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    num = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    den_x = math.sqrt(sum((x - mean_x) ** 2 for x in xs))
    den_y = math.sqrt(sum((y - mean_y) ** 2 for y in ys))
    if den_x == 0 or den_y == 0:
        return 0.0
    return num / (den_x * den_y)


def print_analytics_report(tracker):
    rows = tracker.summary_rows()

    print("\n--- COURSE SUMMARY ---")
    course_codes = sorted(tracker.courses.keys())
    for code in course_codes:
        items = [r for r in rows if r["course_code"] == code]
        avg_att = sum(x["attendance_pct"] for x in items) / len(items)
        avg_marks = sum(x["marks_pct"] for x in items) / len(items)
        short_count = sum(1 for x in items if x["attendance_pct"] < 75.0)
        print(
            f"{code}: Avg Att {avg_att:.1f}% | Avg Marks {avg_marks:.1f}% | "
            f"<75%: {short_count}/{len(items)}"
        )

    print("\n--- RISK COUNTS ---")
    counts = {}
    for r in rows:
        risk = r["risk"]
        counts[risk] = counts.get(risk, 0) + 1

    for risk, count in sorted(counts.items(), key=lambda x: x[1], reverse=True):
        pct = (count / len(rows)) * 100.0 if rows else 0.0
        print(f"{risk:16s}: {count:3d} ({pct:.1f}%)")

    corr = pearson_correlation(
        [r["attendance_pct"] for r in rows],
        [r["marks_pct"] for r in rows],
    )
    print(f"\nAttendance vs. Marks correlation (r): {corr:.2f}")
