
from django.db import models
from accounts.models import Student, Teacher


# =====================================
# TEACHER CLASS
# =====================================

class TeacherClass(models.Model):

    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name="classes"
    )

    class_section = models.CharField(max_length=100)

    students = models.ManyToManyField(
        Student,
        related_name="enrolled_classes",
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["teacher", "class_section"],
                name="unique_teacher_class_section"
            )
        ]

    def __str__(self):
        return f"{self.teacher.name} - {self.class_section}"


# =====================================
# CLASS SCHEDULE
# =====================================

class ClassSchedule(models.Model):

    teacher_class = models.ForeignKey(
        TeacherClass,
        on_delete=models.CASCADE,
        related_name="schedules"
    )

    scheduled_date = models.DateField()

    start_time = models.TimeField()

    end_time = models.TimeField()

    is_completed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "teacher_class",
                    "scheduled_date",
                    "start_time"
                ],
                name="unique_class_schedule"
            )
        ]

    def __str__(self):
        return f"{self.teacher_class.class_section} - {self.scheduled_date}"


# =====================================
# QR SESSION
# =====================================

class QRSession(models.Model):

    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE
    )

    class_section = models.CharField(max_length=100)

    scheduled_class = models.ForeignKey(
        ClassSchedule,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="qr_sessions"
    )

    token = models.CharField(max_length=255, unique=True)

    created_at = models.DateTimeField(auto_now_add=True)

    expires_at = models.DateTimeField()

    def __str__(self):
        return self.class_section


# =====================================
# ATTENDANCE
# =====================================

class Attendance(models.Model):

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE
    )

    qr_session = models.ForeignKey(
        QRSession,
        on_delete=models.CASCADE
    )

    marked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "qr_session"],
                name="unique_student_qr_attendance"
            )
        ]

    def __str__(self):
        return f"{self.student.name} - {self.qr_session.class_section}"

    # CLASS ATTENDANCE
class ClassAttendance(models.Model):

    STATUS_CHOICES = [
        ("Present", "Present"),
        ("Absent", "Absent"),
    ]

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="class_attendance"
    )

    scheduled_class = models.ForeignKey(
        ClassSchedule,
        on_delete=models.CASCADE,
        related_name="attendance_records"
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="Absent"
    )

    marked_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "scheduled_class"],
                name="unique_student_scheduled_attendance"
            )
        ]

    def __str__(self):
        return f"{self.student.name} - {self.status}"
