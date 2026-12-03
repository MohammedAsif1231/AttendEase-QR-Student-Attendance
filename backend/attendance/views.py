
import secrets
from datetime import timedelta, datetime

from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_GET
from django.utils import timezone
from django.db import IntegrityError, transaction
from django.db.models import Count, Q

from accounts.models import Teacher, Student

from .models import (
    QRSession,
    Attendance,
    TeacherClass,
    ClassSchedule,
    ClassAttendance
)


# =====================================
# GENERATE QR CODE
# =====================================

@require_POST
def generate_qr(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return JsonResponse({
            "success": False,
            "message": "Please login first."
        }, status=401)

    try:
        teacher = Teacher.objects.get(id=teacher_id)
    except Teacher.DoesNotExist:
        request.session.pop("teacher_id", None)
        return JsonResponse({
            "success": False,
            "message": "Teacher account not found."
        }, status=401)

    class_section = request.POST.get("class_section", "").strip()
    validity = request.POST.get("validity", "")

    if not class_section or not validity:
        return JsonResponse({
            "success": False,
            "message": "Please fill all fields."
        }, status=400)

    try:
        validity = int(validity)
    except (TypeError, ValueError):
        return JsonResponse({
            "success": False,
            "message": "Invalid QR validity."
        }, status=400)

    if validity < 1 or validity > 10:
        return JsonResponse({
            "success": False,
            "message": "QR validity must be between 1 and 10 minutes."
        }, status=400)

    current_time = timezone.now()
    expiry_time = current_time + timedelta(minutes=validity)

    qr_session = QRSession.objects.create(
        teacher=teacher,
        class_section=class_section,
        token=secrets.token_urlsafe(32),
        expires_at=expiry_time
    )

    return JsonResponse({
        "success": True,
        "message": "QR Code generated successfully.",
        "class_section": qr_session.class_section,
        "validity": validity,
        "token": qr_session.token,
        "expires_at": qr_session.expires_at.isoformat()
    })


# =====================================
# MARK STUDENT ATTENDANCE
# =====================================

@require_POST
def mark_attendance(request):

    student_id = request.session.get("student_id")

    if not student_id:
        return JsonResponse({
            "success": False,
            "message": "Please login first."
        }, status=401)

    try:
        student = Student.objects.get(id=student_id)
    except Student.DoesNotExist:
        request.session.pop("student_id", None)
        return JsonResponse({
            "success": False,
            "message": "Student account not found."
        }, status=401)

    token = request.POST.get("token", "").strip()

    if not token:
        return JsonResponse({
            "success": False,
            "message": "QR token is missing."
        }, status=400)

    try:
        qr_session = QRSession.objects.select_related(
            "scheduled_class__teacher_class"
        ).get(token=token)
    except QRSession.DoesNotExist:
        return JsonResponse({
            "success": False,
            "message": "Invalid QR Code."
        }, status=404)

    if timezone.now() >= qr_session.expires_at:
        return JsonResponse({
            "success": False,
            "message": "This QR Code has expired. Ask your teacher to generate a new QR."
        }, status=400)

    scheduled_class = qr_session.scheduled_class

    # Check enrollment when QR is linked to a scheduled class

    if scheduled_class:

        if scheduled_class.is_completed:
            return JsonResponse({
                "success": False,
                "message": "This class has already been completed."
            }, status=400)

        if not scheduled_class.teacher_class.students.filter(
            id=student.id
        ).exists():
            return JsonResponse({
                "success": False,
                "message": "You are not enrolled in this class."
            }, status=403)

    try:
        with transaction.atomic():

            attendance, created = Attendance.objects.get_or_create(
                student=student,
                qr_session=qr_session
            )

            if created and scheduled_class:

                ClassAttendance.objects.get_or_create(
                    student=student,
                    scheduled_class=scheduled_class,
                    defaults={
                        "status": "Present",
                        "marked_at": timezone.now()
                    }
                )

    except IntegrityError:
        return JsonResponse({
            "success": False,
            "message": "Attendance could not be saved. Please try again."
        }, status=400)

    if not created:
        return JsonResponse({
            "success": False,
            "message": "Your attendance is already marked for this QR session."
        }, status=400)

    return JsonResponse({
        "success": True,
        "message": "Attendance marked successfully.",
        "student_name": student.name,
        "class_section": qr_session.class_section,
        "marked_at": attendance.marked_at.isoformat()
    })


# =====================================
# STUDENT MY ATTENDANCE
# =====================================

@require_GET
def student_my_attendance(request):

    student_id = request.session.get("student_id")

    if not student_id:
        return JsonResponse({
            "success": False,
            "message": "Please login first."
        }, status=401)

    try:
        student = Student.objects.get(id=student_id)
    except Student.DoesNotExist:
        request.session.pop("student_id", None)
        return JsonResponse({
            "success": False,
            "message": "Student account not found."
        }, status=401)

    attendance_records = (
        Attendance.objects
        .filter(student=student)
        .select_related("qr_session")
        .order_by("-marked_at")
    )

    records = []

    for attendance in attendance_records:

        records.append({
            "date": timezone.localtime(
                attendance.marked_at
            ).strftime("%d-%m-%Y"),

            "class_section": attendance.qr_session.class_section,

            "status": "Present",

            "marked_at": timezone.localtime(
                attendance.marked_at
            ).strftime("%I:%M %p")
        })

    # Include scheduled-class attendance records

    scheduled_records = (
        ClassAttendance.objects
        .filter(student=student)
        .select_related("scheduled_class__teacher_class")
        .order_by("-scheduled_class__scheduled_date")
    )

    for record in scheduled_records:

        if record.status == "Present" and Attendance.objects.filter(
            student=student,
            qr_session__scheduled_class=record.scheduled_class
        ).exists():
            continue

        records.append({
            "date": record.scheduled_class.scheduled_date.strftime(
                "%d-%m-%Y"
            ),
            "class_section": record.scheduled_class.teacher_class.class_section,
            "status": record.status,
            "marked_at": (
                timezone.localtime(record.marked_at).strftime("%I:%M %p")
                if record.marked_at else "—"
            )
        })

    records.sort(
        key=lambda item: (
            timezone.datetime.strptime(
                item["date"], "%d-%m-%Y"
            )
        ),
        reverse=True
    )

    total_present = sum(
        1 for record in records
        if record["status"] == "Present"
    )

    return JsonResponse({
        "success": True,
        "student_name": student.name,
        "total_present": total_present,
        "attendance": records
    })


# =====================================
# STUDENT DASHBOARD DATA
# =====================================

@require_GET
def student_dashboard(request):

    student_id = request.session.get("student_id")

    if not student_id:
        return JsonResponse({
            "success": False,
            "message": "Please login first."
        }, status=401)

    try:
        student = Student.objects.get(id=student_id)
    except Student.DoesNotExist:
        request.session.pop("student_id", None)
        return JsonResponse({
            "success": False,
            "message": "Student account not found."
        }, status=401)

    # Normal QR attendance
    qr_attendance = Attendance.objects.filter(
        student=student,
        qr_session__scheduled_class__isnull=True
    ).count()

    # Scheduled class attendance
    class_records = ClassAttendance.objects.filter(
        student=student,
        scheduled_class__is_completed=True
    )

    scheduled_present = class_records.filter(
        status="Present"
    ).count()

    scheduled_absent = class_records.filter(
        status="Absent"
    ).count()

    present_classes = qr_attendance + scheduled_present
    absent_classes = scheduled_absent
    total_classes = present_classes + absent_classes

    percentage = (
        round((present_classes / total_classes) * 100, 2)
        if total_classes else 0
    )

    return JsonResponse({
        "success": True,
        "student": {
            "name": student.name,
            "roll": student.roll_number,
            "course": student.course
        },
        "total_classes": total_classes,
        "present_classes": present_classes,
        "absent_classes": absent_classes,
        "attendance_percentage": percentage
    })


# =====================================
# TEACHER ATTENDANCE LIST
# =====================================

@require_GET
def teacher_attendance_list(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return JsonResponse({
            "success": False,
            "message": "Please login first."
        }, status=401)

    try:
        teacher = Teacher.objects.get(id=teacher_id)
    except Teacher.DoesNotExist:
        request.session.pop("teacher_id", None)
        return JsonResponse({
            "success": False,
            "message": "Teacher account not found."
        }, status=401)

    records = Attendance.objects.filter(
        qr_session__teacher=teacher
    ).select_related(
        "student",
        "qr_session"
    ).order_by("-marked_at")

    search = request.GET.get("search", "").strip()

    if search:
        records = records.filter(
            Q(student__name__icontains=search) |
            Q(student__roll_number__icontains=search)
        )

    selected_date = request.GET.get("date", "").strip()

    if selected_date:
        records = records.filter(
            marked_at__date=selected_date
        )

    attendance_data = []

    for record in records:

        attendance_data.append({
            "roll_number": record.student.roll_number,
            "student_name": record.student.name,
            "class_section": record.qr_session.class_section,
            "date": timezone.localtime(
                record.marked_at
            ).strftime("%Y-%m-%d"),
            "time": timezone.localtime(
                record.marked_at
            ).strftime("%I:%M %p"),
            "status": "Present"
        })

    # Add scheduled absent records

    absent_records = ClassAttendance.objects.filter(
        scheduled_class__teacher_class__teacher=teacher,
        status="Absent"
    ).select_related(
        "student",
        "scheduled_class__teacher_class"
    )

    for record in absent_records:

        attendance_data.append({
            "roll_number": record.student.roll_number,
            "student_name": record.student.name,
            "class_section": record.scheduled_class.teacher_class.class_section,
            "date": record.scheduled_class.scheduled_date.strftime("%Y-%m-%d"),
            "time": "—",
            "status": "Absent"
        })

    return JsonResponse({
        "success": True,
        "attendance": attendance_data
    })


# =====================================
# TEACHER DASHBOARD STATISTICS
# =====================================

@require_GET
def teacher_dashboard_stats(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return JsonResponse({
            "success": False,
            "message": "Please login first."
        }, status=401)

    try:
        teacher = Teacher.objects.get(id=teacher_id)
    except Teacher.DoesNotExist:
        request.session.pop("teacher_id", None)
        return JsonResponse({
            "success": False,
            "message": "Teacher account not found."
        }, status=401)

    sessions = QRSession.objects.filter(
        teacher=teacher
    )

    records = Attendance.objects.filter(
        qr_session__teacher=teacher
    )

    students_attended = records.values(
        "student"
    ).distinct().count()

    present_today = records.filter(
        marked_at__date=timezone.localdate()
    ).count()

    return JsonResponse({
        "success": True,
        "teacher": {
            "name": teacher.name
        },
        "stats": {
            "students_attended": students_attended,
            "present_today": present_today,
            "total_attendance": records.count(),
            "total_qr_sessions": sessions.count()
        }
    })


# =====================================
# CREATE TEACHER CLASS
# =====================================

@require_POST
def create_teacher_class(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return JsonResponse({
            "success": False,
            "message": "Please login first."
        }, status=401)

    try:
        teacher = Teacher.objects.get(id=teacher_id)
    except Teacher.DoesNotExist:
        request.session.pop("teacher_id", None)
        return JsonResponse({
            "success": False,
            "message": "Teacher account not found."
        }, status=401)

    class_section = request.POST.get(
        "class_section", ""
    ).strip()

    if not class_section:
        return JsonResponse({
            "success": False,
            "message": "Class name is required."
        }, status=400)

    if len(class_section) > 100:
        return JsonResponse({
            "success": False,
            "message": "Class name cannot exceed 100 characters."
        }, status=400)

    try:
        teacher_class = TeacherClass.objects.create(
            teacher=teacher,
            class_section=class_section
        )
    except IntegrityError:
        return JsonResponse({
            "success": False,
            "message": "You already created this class."
        }, status=400)

    return JsonResponse({
        "success": True,
        "message": "Class created successfully.",
        "class": {
            "id": teacher_class.id,
            "class_section": teacher_class.class_section
        }
    })


# =====================================
# VIEW TEACHER CLASSES
# =====================================

@require_GET
def teacher_classes(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return JsonResponse({
            "success": False,
            "message": "Please login first."
        }, status=401)

    try:
        teacher = Teacher.objects.get(id=teacher_id)
    except Teacher.DoesNotExist:
        request.session.pop("teacher_id", None)
        return JsonResponse({
            "success": False,
            "message": "Teacher account not found."
        }, status=401)

    classes = TeacherClass.objects.filter(
        teacher=teacher
    ).annotate(
        student_count=Count("students")
    ).order_by("class_section")

    class_data = []

    for item in classes:
        class_data.append({
            "id": item.id,
            "class_section": item.class_section,
            "student_count": item.student_count
        })

    return JsonResponse({
        "success": True,
        "classes": class_data
    })


# =====================================
# VIEW REGISTERED STUDENTS
# =====================================

@require_GET
def available_students(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return JsonResponse({
            "success": False,
            "message": "Please login first."
        }, status=401)

    if not Teacher.objects.filter(id=teacher_id).exists():
        request.session.pop("teacher_id", None)
        return JsonResponse({
            "success": False,
            "message": "Teacher account not found."
        }, status=401)

    students = Student.objects.all().order_by("roll_number")

    search = request.GET.get("search", "").strip()

    if search:
        students = students.filter(
            Q(name__icontains=search) |
            Q(roll_number__icontains=search) |
            Q(email__icontains=search)
        )

    student_data = []

    for student in students:
        student_data.append({
            "id": student.id,
            "name": student.name,
            "roll_number": student.roll_number,
            "course": student.course
        })

    return JsonResponse({
        "success": True,
        "students": student_data
    })


# =====================================
# ADD STUDENTS TO TEACHER CLASS
# =====================================

@require_POST
def add_students_to_class(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return JsonResponse({
            "success": False,
            "message": "Please login first."
        }, status=401)

    try:
        teacher = Teacher.objects.get(id=teacher_id)
    except Teacher.DoesNotExist:
        request.session.pop("teacher_id", None)
        return JsonResponse({
            "success": False,
            "message": "Teacher account not found."
        }, status=401)

    class_id = request.POST.get("class_id", "").strip()
    student_ids = request.POST.getlist("student_ids")

    if not class_id or not student_ids:
        return JsonResponse({
            "success": False,
            "message": "Select a class and at least one student."
        }, status=400)

    try:
        teacher_class = TeacherClass.objects.get(
            id=class_id,
            teacher=teacher
        )
    except (TeacherClass.DoesNotExist, ValueError):
        return JsonResponse({
            "success": False,
            "message": "Class not found."
        }, status=404)

    try:
        selected_ids = [int(item) for item in student_ids]
    except (TypeError, ValueError):
        return JsonResponse({
            "success": False,
            "message": "Invalid student selection."
        }, status=400)

    valid_ids = set(
        Student.objects.filter(
            id__in=selected_ids
        ).values_list("id", flat=True)
    )

    if len(valid_ids) != len(set(selected_ids)):
        return JsonResponse({
            "success": False,
            "message": "One or more selected students do not exist."
        }, status=400)

    teacher_class.students.add(*valid_ids)

    return JsonResponse({
        "success": True,
        "message": "Students added to class successfully.",
        "total_students": teacher_class.students.count()
    })


# =====================================
# VIEW STUDENTS IN A TEACHER CLASS
# =====================================

@require_GET
def class_students(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return JsonResponse({
            "success": False,
            "message": "Please login first."
        }, status=401)

    try:
        teacher = Teacher.objects.get(id=teacher_id)
    except Teacher.DoesNotExist:
        request.session.pop("teacher_id", None)
        return JsonResponse({
            "success": False,
            "message": "Teacher account not found."
        }, status=401)

    class_id = request.GET.get("class_id", "").strip()

    try:
        teacher_class = TeacherClass.objects.get(
            id=class_id,
            teacher=teacher
        )
    except (TeacherClass.DoesNotExist, ValueError):
        return JsonResponse({
            "success": False,
            "message": "Class not found."
        }, status=404)

    students = teacher_class.students.all().order_by("roll_number")

    return JsonResponse({
        "success": True,
        "class_section": teacher_class.class_section,
        "students": [
            {
                "id": student.id,
                "name": student.name,
                "roll_number": student.roll_number,
                "course": student.course
            }
            for student in students
        ]
    })


# =====================================
# CREATE CLASS SCHEDULE
# =====================================

@require_POST
def create_class_schedule(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return JsonResponse({
            "success": False,
            "message": "Please login first."
        }, status=401)

    try:
        teacher = Teacher.objects.get(id=teacher_id)
    except Teacher.DoesNotExist:
        request.session.pop("teacher_id", None)
        return JsonResponse({
            "success": False,
            "message": "Teacher account not found."
        }, status=401)

    class_id = request.POST.get("class_id", "").strip()
    scheduled_date = request.POST.get("scheduled_date", "").strip()
    start_time = request.POST.get("start_time", "").strip()
    end_time = request.POST.get("end_time", "").strip()

    if not all([class_id, scheduled_date, start_time, end_time]):
        return JsonResponse({
            "success": False,
            "message": "Please fill all schedule fields."
        }, status=400)

    try:
        teacher_class = TeacherClass.objects.get(
            id=class_id,
            teacher=teacher
        )
    except (TeacherClass.DoesNotExist, ValueError):
        return JsonResponse({
            "success": False,
            "message": "Class not found."
        }, status=404)

    try:
        schedule_date = datetime.strptime(
            scheduled_date, "%Y-%m-%d"
        ).date()

        schedule_start = datetime.strptime(
            start_time, "%H:%M"
        ).time()

        schedule_end = datetime.strptime(
            end_time, "%H:%M"
        ).time()

    except ValueError:
        return JsonResponse({
            "success": False,
            "message": "Invalid date or time format."
        }, status=400)

    if schedule_date < timezone.localdate():
        return JsonResponse({
            "success": False,
            "message": "You cannot schedule a class in the past."
        }, status=400)

    if schedule_start >= schedule_end:
        return JsonResponse({
            "success": False,
            "message": "End time must be later than start time."
        }, status=400)

    start_datetime = timezone.make_aware(
        datetime.combine(schedule_date, schedule_start),
        timezone.get_current_timezone()
    )

    if start_datetime <= timezone.now():
        return JsonResponse({
            "success": False,
            "message": "Please select a future class time."
        }, status=400)

    try:
        schedule = ClassSchedule.objects.create(
            teacher_class=teacher_class,
            scheduled_date=schedule_date,
            start_time=schedule_start,
            end_time=schedule_end
        )

    except IntegrityError:
        return JsonResponse({
            "success": False,
            "message": "A class is already scheduled at this date and start time."
        }, status=400)

    return JsonResponse({
        "success": True,
        "message": "Class scheduled successfully.",
        "schedule": {
            "id": schedule.id,
            "class_section": teacher_class.class_section,
            "scheduled_date": schedule.scheduled_date.strftime("%Y-%m-%d"),
            "start_time": schedule.start_time.strftime("%H:%M"),
            "end_time": schedule.end_time.strftime("%H:%M"),
            "is_completed": schedule.is_completed
        }
    })


# =====================================
# VIEW TEACHER CLASS SCHEDULES
# =====================================

@require_GET
def teacher_schedules(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return JsonResponse({
            "success": False,
            "message": "Please login first."
        }, status=401)

    try:
        teacher = Teacher.objects.get(id=teacher_id)
    except Teacher.DoesNotExist:
        request.session.pop("teacher_id", None)
        return JsonResponse({
            "success": False,
            "message": "Teacher account not found."
        }, status=401)

    schedules = ClassSchedule.objects.filter(
        teacher_class__teacher=teacher
    ).select_related(
        "teacher_class"
    ).order_by(
        "-scheduled_date",
        "-start_time"
    )

    schedule_data = []

    for schedule in schedules:
        schedule_data.append({
            "id": schedule.id,
            "class_section": schedule.teacher_class.class_section,
            "scheduled_date": schedule.scheduled_date.strftime("%Y-%m-%d"),
            "start_time": schedule.start_time.strftime("%H:%M"),
            "end_time": schedule.end_time.strftime("%H:%M"),
            "is_completed": schedule.is_completed,
            "student_count": schedule.teacher_class.students.count()
        })

    return JsonResponse({
        "success": True,
        "schedules": schedule_data
    })


# =====================================
# COMPLETE CLASS AND MARK ABSENT
# =====================================

@require_POST
def complete_class(request):

    teacher_id = request.session.get("teacher_id")

    if not teacher_id:
        return JsonResponse({
            "success": False,
            "message": "Please login first."
        }, status=401)

    try:
        teacher = Teacher.objects.get(id=teacher_id)
    except Teacher.DoesNotExist:
        request.session.pop("teacher_id", None)
        return JsonResponse({
            "success": False,
            "message": "Teacher account not found."
        }, status=401)

    schedule_id = request.POST.get("schedule_id", "").strip()

    if not schedule_id:
        return JsonResponse({
            "success": False,
            "message": "Schedule ID is required."
        }, status=400)

    try:
        with transaction.atomic():

            schedule = ClassSchedule.objects.select_for_update().get(
                id=schedule_id,
                teacher_class__teacher=teacher
            )

            if schedule.is_completed:
                return JsonResponse({
                    "success": False,
                    "message": "This class is already completed."
                }, status=400)

            end_datetime = timezone.make_aware(
                datetime.combine(
                    schedule.scheduled_date,
                    schedule.end_time
                ),
                timezone.get_current_timezone()
            )

            if timezone.now() < end_datetime:
                return JsonResponse({
                    "success": False,
                    "message": "You can complete this class only after its scheduled end time."
                }, status=400)

            enrolled_students = schedule.teacher_class.students.all()

            existing_student_ids = ClassAttendance.objects.filter(
                scheduled_class=schedule
            ).values_list("student_id", flat=True)

            absent_records = []

            for student in enrolled_students:
                if student.id not in existing_student_ids:
                    absent_records.append(
                        ClassAttendance(
                            student=student,
                            scheduled_class=schedule,
                            status="Absent"
                        )
                    )

            ClassAttendance.objects.bulk_create(
                absent_records,
                ignore_conflicts=True
            )

            schedule.is_completed = True
            schedule.save(update_fields=["is_completed"])

    except ClassSchedule.DoesNotExist:
        return JsonResponse({
            "success": False,
            "message": "Schedule not found."
        }, status=404)

    except (TypeError, ValueError):
        return JsonResponse({
            "success": False,
            "message": "Invalid schedule ID."
        }, status=400)

    return JsonResponse({
        "success": True,
        "message": "Class completed successfully. Absent attendance has been updated.",
        "absent_count": len(absent_records)
    })
