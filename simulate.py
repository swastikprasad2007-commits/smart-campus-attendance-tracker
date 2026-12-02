import random
from datetime import date, timedelta
from models import Assessment, Course, Faculty, Student
from tracker import AttendanceTracker


def build_simulated_tracker(seed=2026):
    rng = random.Random(seed)
    tracker = AttendanceTracker()

    courses = [
        Course("CSE101", "Python Programming", 4, 40, day_of_week="Wednesday", slot_time="Mid-day"),
        Course("MAT102", "Engineering Mathematics", 4, 40, day_of_week="Friday", slot_time="Early Morning"),
        Course("PHY103", "Engineering Physics", 4, 40, day_of_week="Wednesday", slot_time="Mid-day"),
        Course("ENG104", "Communication Skills", 2, 40, day_of_week="Friday", slot_time="Afternoon"),
        Course("ECE105", "Basic Electronics", 4, 40, day_of_week="Thursday", slot_time="Early Morning"),
    ]
    for c in courses:
        tracker.add_course(c)

    fac = Faculty("Nitin Mishra", "nitin.mishra@bennett.edu.in", "FAC001")
    for c in courses:
        fac.assign(c.code)
    tracker.add_faculty(fac)

    for i in range(40):
        if i == 0:
            enroll_id = "S26CSEU3237"
            name = "Pallavi Singh"
            email = "pallavi.singh@bennett.edu.in"
            med_leave = False
        else:
            enroll_id = f"S26CSEU{3200 + i}"
            name = f"Student {i + 1:02d}"
            email = f"student{i + 1:02d}@bennett.edu.in"
            med_leave = i in {7, 14, 21, 28}

        student = Student(name, email, enroll_id, semester=1, medical_leave=med_leave)
        tracker.add_student(student)
        for c in courses:
            tracker.enroll_student(enroll_id, c.code)

    base_probs = {
        "CSE101": 0.83,
        "MAT102": 0.75,
        "PHY103": 0.84,
        "ENG104": 0.77,
        "ECE105": 0.81,
    }
    start_date = date(2026, 8, 10)

    for c_idx, course in enumerate(courses):
        for s in range(course.planned_sessions):
            session_date = (start_date + timedelta(days=s * 3 + c_idx)).isoformat()
            for st_idx, student in enumerate(tracker.students.values()):
                prob = base_probs[course.code]
                if course.day_of_week == "Friday":
                    prob -= 0.04
                if course.slot_time == "Early Morning":
                    prob -= 0.03
                if st_idx % 8 == 3 and s >= 28:
                    prob -= 0.35
                if st_idx % 5 == 0:
                    prob += 0.12

                prob = max(0.25, min(0.98, prob))
                present = rng.random() < prob
                tracker.mark(student.enrollment_id, course.code, session_date, present)
            tracker.close_session(course.code, session_date)

        for st_idx, student in enumerate(tracker.students.values()):
            _, _, att_pct = tracker.attendance_for(student.enrollment_id, course.code)
            base_marks = 45.0 + (att_pct * 0.25) + rng.uniform(-10.0, 12.0)
            if st_idx % 13 == 0:
                base_marks = rng.uniform(22.0, 38.0)

            exams = [("Quiz 1", 15), ("Midterm", 30), ("Quiz 2", 15), ("Assignment", 40)]
            for exam_name, max_pts in exams:
                pct = max(10.0, min(98.0, base_marks + rng.uniform(-6.0, 6.0)))
                score = round((pct / 100.0) * max_pts, 2)
                tracker.add_assessment(
                    Assessment(student.enrollment_id, course.code, exam_name, score, max_pts)
                )

    return tracker


if __name__ == "__main__":
    sim = build_simulated_tracker()
    print("Attendance records:", len(sim.records))
    print("Assessment records:", len(sim.assessments))
