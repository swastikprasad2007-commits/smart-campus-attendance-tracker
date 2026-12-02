import math

MIN_ATTENDANCE = 75.0
CONDONATION_FLOOR = 65.0
HIGH_ATTENDANCE = 85.0
RECENT_TREND_FLOOR = 60.0
PASS_MARKS = 40.0
GOOD_MARKS = 60.0


def attendance_percent(present, total):
    if total <= 0:
        return 0.0
    return (present / total) * 100.0


def classes_needed(present, total, target=MIN_ATTENDANCE):
    if total <= 0 or attendance_percent(present, total) >= target:
        return 0
    if target >= 100.0:
        return -1
    needed = (target * total - 100.0 * present) / (100.0 - target)
    return max(0, math.ceil(needed))


def classify(att_pct, marks_pct, recent_att_pct, medical_leave, present, total, remaining):
    if att_pct >= MIN_ATTENDANCE:
        if marks_pct < PASS_MARKS:
            return "Academic Risk", "attendance fine but marks below pass line"
        if att_pct >= HIGH_ATTENDANCE and marks_pct >= GOOD_MARKS:
            return "Safe", "strong attendance and marks"
        if recent_att_pct < RECENT_TREND_FLOOR:
            return "Watch", "recent attendance is slipping"
        return "Safe", "meets attendance and marks criteria"

    if att_pct >= CONDONATION_FLOOR:
        if medical_leave:
            return "Condonable", "approved medical leave, within condonation range"
        need = classes_needed(present, total, MIN_ATTENDANCE)
        if need <= remaining:
            return "Attendance Risk", f"needs {need} straight classes, {remaining} left"
        return "Likely Detained", "cannot reach 75% even if attends every remaining class"

    return "Critical", "below 65%, outside condonation range"
