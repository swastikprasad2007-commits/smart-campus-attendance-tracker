import csv
from models import AttendanceRecord
from risk_engine import attendance_percent, classify


class AttendanceTracker:
    def __init__(self):
        self.students = {}
        self.faculty = {}
        self.courses = {}
        self.records = []
        self.assessments = []
        self._counters = {}
        self._closed_sessions = set()

    def add_student(self, student):
        if student.enrollment_id in self.students:
            raise ValueError("Duplicate enrollment ID.")
        for s in self.students.values():
            if s.email.lower() == student.email.lower():
                raise ValueError("Duplicate student email.")
        self.students[student.enrollment_id] = student

    def add_faculty(self, fac):
        if fac.employee_id in self.faculty:
            raise ValueError("Duplicate faculty ID.")
        self.faculty[fac.employee_id] = fac

    def add_course(self, course):
        if course.code in self.courses:
            raise ValueError("Duplicate course code.")
        self.courses[course.code] = course

    def enroll_student(self, enrollment_id, course_code):
        code = course_code.strip().upper()
        if enrollment_id not in self.students or code not in self.courses:
            raise KeyError("Student or course not found.")
        self.students[enrollment_id].enroll(code)
        self._counters.setdefault((enrollment_id, code), [0, 0])

    def mark(self, enrollment_id, course_code, date, present):
        code = course_code.strip().upper()
        if code not in self.courses or enrollment_id not in self.students:
            raise KeyError("Student or course not found.")
        if (code, date) in self._closed_sessions:
            raise RuntimeError("Session already closed.")

        rec = AttendanceRecord(enrollment_id, code, date, present)
        self.records.append(rec)

        pair = (enrollment_id, code)
        if pair not in self._counters:
            self._counters[pair] = [0, 0]
        self._counters[pair][1] += 1
        if present:
            self._counters[pair][0] += 1
        return rec

    def close_session(self, course_code, date):
        code = course_code.strip().upper()
        if code not in self.courses:
            raise KeyError("Course not found.")
        if (code, date) not in self._closed_sessions:
            self._closed_sessions.add((code, date))
            self.courses[code].held_sessions += 1

    def attendance_for(self, enrollment_id, course_code):
        code = course_code.strip().upper()
        present, total = self._counters.get((enrollment_id, code), [0, 0])
        return present, total, attendance_percent(present, total)

    def recent_attendance_percent(self, enrollment_id, course_code, window=5):
        code = course_code.strip().upper()
        course_recs = [
            r.present for r in self.records
            if r.enrollment_id == enrollment_id and r.course_code == code
        ]
        if not course_recs:
            return 0.0
        recent = course_recs[-window:]
        present_count = sum(1 for p in recent if p)
        return (present_count / len(recent)) * 100.0

    def add_assessment(self, assessment):
        if assessment.enrollment_id not in self.students or assessment.course_code not in self.courses:
            raise KeyError("Student or course not found.")
        self.assessments.append(assessment)

    def marks_for(self, enrollment_id, course_code):
        code = course_code.strip().upper()
        scores = [
            a.percent() for a in self.assessments
            if a.enrollment_id == enrollment_id and a.course_code == code
        ]
        if not scores:
            return 0.0
        return sum(scores) / len(scores)

    def summary_rows(self, enrollment_id=None):
        if enrollment_id and enrollment_id in self.students:
            students = [self.students[enrollment_id]]
        else:
            students = list(self.students.values())

        rows = []
        for student in students:
            for code in student.enrolled_courses:
                course = self.courses[code]
                present, total, att_pct = self.attendance_for(student.enrollment_id, code)
                recent_pct = self.recent_attendance_percent(student.enrollment_id, code)
                marks_pct = self.marks_for(student.enrollment_id, code)
                remaining = course.remaining_sessions()
                risk, reason = classify(
                    att_pct, marks_pct, recent_pct, student.medical_leave,
                    present, total, remaining
                )
                rows.append({
                    "enrollment_id": student.enrollment_id,
                    "student_name": student.name,
                    "course_code": code,
                    "course_title": course.title,
                    "present": present,
                    "total": total,
                    "attendance_pct": round(att_pct, 2),
                    "recent_5_pct": round(recent_pct, 2),
                    "marks_pct": round(marks_pct, 2),
                    "remaining_sessions": remaining,
                    "risk": risk,
                    "reason": reason,
                })
        return rows

    def save_csv(self, output_path="summary.csv", enrollment_id=None):
        rows = self.summary_rows(enrollment_id=enrollment_id)
        if not rows:
            return output_path
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        return output_path
