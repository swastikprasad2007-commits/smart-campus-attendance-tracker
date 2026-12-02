import argparse
from simulate import build_simulated_tracker
from analytics import print_analytics_report


def run_student_report(enrollment_id: str, export_csv: bool = False, show_analytics: bool = False) -> None:
    tracker = build_simulated_tracker(seed=2026)

    if enrollment_id not in tracker.students:
        print(f"Student '{enrollment_id}' not found in simulated dataset.")
        print("Try: python main.py S26CSEU3237")
        return

    student = tracker.students[enrollment_id]
    print(student.describe())
    print("-" * 78)

    rows = tracker.summary_rows(enrollment_id=enrollment_id)
    for r in rows:
        print(
            f"{r['course_code']} | Att: {r['attendance_pct']:5.1f}% "
            f"(Last 5: {r['recent_5_pct']:5.1f}%) | Marks: {r['marks_pct']:5.1f}% | "
            f"Risk: {r['risk']} -> {r['reason']}"
        )

    if export_csv:
        out_path = tracker.save_csv("summary.csv")
        print(f"\nExported full summary to {out_path}")

    if show_analytics:
        print_analytics_report(tracker)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Smart Campus Attendance & Performance Tracker CLI"
    )
    parser.add_argument(
        "enrollment_id",
        nargs="?",
        default="S26CSEU3237",
        help="Student enrollment ID (e.g., S26CSEU3237)",
    )
    parser.add_argument(
        "--csv",
        action="store_true",
        help="Export summary.csv for all student-course pairs",
    )
    parser.add_argument(
        "--analytics",
        action="store_true",
        help="Print course breakdown and risk distribution analytics",
    )
    args = parser.parse_args()
    run_student_report(
        enrollment_id=args.enrollment_id,
        export_csv=args.csv,
        show_analytics=args.analytics,
    )


if __name__ == "__main__":
    main()
