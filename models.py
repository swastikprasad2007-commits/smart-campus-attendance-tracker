class Person:
    def __init__(self, name, email):
        self._name = name.strip()
        self._email = email.strip()

    @property
    def name(self):
        return self._name

    @property
    def email(self):
        return self._email

    def describe(self):
        return f"{self._name} ({self._email})"


class Student(Person):
    def __init__(self, name, email, enrollment_id, semester=1, medical_leave=False):
        super().__init__(name, email)
        self._enrollment_id = enrollment_id.strip()
        self.semester = semester
        self.medical_leave = medical_leave
        self.enrolled_courses = []

    @property
    def enrollment_id(self):
        return self._enrollment_id

    def enroll(self, course_code):
        code = course_code.strip().upper()
        if code not in self.enrolled_courses:
            self.enrolled_courses.append(code)

    def describe(self):
        leave = " [Medical Leave]" if self.medical_leave else ""
        return f"Student: {self.name} ({self._enrollment_id}), Sem {self.semester}{leave}"


class Faculty(Person):
    def __init__(self, name, email, employee_id):
        super().__init__(name, email)
        self.employee_id = employee_id.strip()
        self.assigned_courses = []

    def assign(self, course_code):
        code = course_code.strip().upper()
        if code not in self.assigned_courses:
            self.assigned_courses.append(code)

    def describe(self):
        return f"Faculty: {self.name} ({self.employee_id})"


class Course:
    def __init__(self, code, title, credits, planned_sessions, held_sessions=0, day_of_week="Monday", slot_time="Mid-day"):
        self.code = code.strip().upper()
        self.title = title
        self.credits = credits
        self.planned_sessions = planned_sessions
        self.held_sessions = held_sessions
        self.day_of_week = day_of_week
        self.slot_time = slot_time

    def remaining_sessions(self):
        left = self.planned_sessions - self.held_sessions
        return left if left > 0 else 0


class AttendanceRecord:
    def __init__(self, enrollment_id, course_code, date, present):
        self.enrollment_id = enrollment_id
        self.course_code = course_code.strip().upper()
        self.date = date
        self.present = bool(present)

    def as_row(self):
        return {
            "enrollment_id": self.enrollment_id,
            "course_code": self.course_code,
            "date": self.date,
            "present": 1 if self.present else 0,
        }


class Assessment:
    def __init__(self, enrollment_id, course_code, exam_type, score, max_score):
        if max_score <= 0:
            raise ValueError("Max score must be greater than 0.")
        if score < 0 or score > max_score:
            raise ValueError("Score must be between 0 and max_score.")
        self.enrollment_id = enrollment_id
        self.course_code = course_code.strip().upper()
        self.exam_type = exam_type
        self.score = score
        self.max_score = max_score

    def percent(self):
        return (self.score / self.max_score) * 100.0
