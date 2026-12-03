
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import ensure_csrf_cookie
from django.middleware.csrf import get_token
from django.contrib.auth.hashers import make_password, check_password

from .models import Student, Teacher


@ensure_csrf_cookie
def get_csrf_token(request):
    return JsonResponse({
        "csrfToken": get_token(request)
    })


@require_POST
def student_register(request):
    name = request.POST.get("name", "").strip()
    roll_number = request.POST.get("roll", "").strip()
    email = request.POST.get("email", "").strip().lower()
    phone = request.POST.get("phone", "").strip()
    course = request.POST.get("course", "").strip()
    password = request.POST.get("password", "")

    if not all([name, roll_number, email, phone, course, password]):
        return JsonResponse({
            "success": False,
            "message": "All fields are required."
        }, status=400)

    if Student.objects.filter(email=email).exists():
        return JsonResponse({
            "success": False,
            "message": "Email already registered."
        }, status=400)

    if Student.objects.filter(roll_number=roll_number).exists():
        return JsonResponse({
            "success": False,
            "message": "Roll number already registered."
        }, status=400)

    Student.objects.create(
        name=name,
        roll_number=roll_number,
        email=email,
        phone=phone,
        course=course,
        password=make_password(password)
    )

    return JsonResponse({
        "success": True,
        "message": "Student registered successfully."
    })


@require_POST
def teacher_register(request):
    name = request.POST.get("name", "").strip()
    email = request.POST.get("email", "").strip().lower()
    password = request.POST.get("password", "")

    if not all([name, email, password]):
        return JsonResponse({
            "success": False,
            "message": "All fields are required."
        }, status=400)

    if Teacher.objects.filter(email=email).exists():
        return JsonResponse({
            "success": False,
            "message": "Email already registered."
        }, status=400)

    Teacher.objects.create(
        name=name,
        email=email,
        password=make_password(password)
    )

    return JsonResponse({
        "success": True,
        "message": "Teacher registered successfully."
    })


@require_POST
def student_login(request):
    email = request.POST.get("email", "").strip().lower()
    password = request.POST.get("password", "")

    try:
        student = Student.objects.get(email=email)
    except Student.DoesNotExist:
        return JsonResponse({
            "success": False,
            "message": "Invalid email or password."
        }, status=401)

    if not check_password(password, student.password):
        return JsonResponse({
            "success": False,
            "message": "Invalid email or password."
        }, status=401)

    request.session["student_id"] = student.id

    return JsonResponse({
        "success": True,
        "message": "Student login successful.",
        "student": {
            "id": student.id,
            "name": student.name,
            "roll": student.roll_number,
            "email": student.email,
            "course": student.course
        }
    })


@require_POST
def teacher_login(request):
    name = request.POST.get("name", "").strip()
    password = request.POST.get("password", "")

    teachers = Teacher.objects.filter(name__iexact=name)

    for teacher in teachers:
        if check_password(password, teacher.password):

            request.session["teacher_id"] = teacher.id

            return JsonResponse({
                "success": True,
                "message": "Teacher login successful.",
                "teacher": {
                    "id": teacher.id,
                    "name": teacher.name,
                    "email": teacher.email
                }
            })

    return JsonResponse({
        "success": False,
        "message": "Invalid teacher name or password."
    }, status=401)


from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_GET
from django.views.decorators.csrf import ensure_csrf_cookie
from django.middleware.csrf import get_token
from django.contrib.auth.hashers import make_password, check_password

from .models import Student, Teacher


@ensure_csrf_cookie
def get_csrf_token(request):
    return JsonResponse({
        "csrfToken": get_token(request)
    })


@require_POST
def student_register(request):
    name = request.POST.get("name", "").strip()
    roll_number = request.POST.get("roll", "").strip()
    email = request.POST.get("email", "").strip().lower()
    phone = request.POST.get("phone", "").strip()
    course = request.POST.get("course", "").strip()
    password = request.POST.get("password", "")

    if not all([name, roll_number, email, phone, course, password]):
        return JsonResponse({
            "success": False,
            "message": "All fields are required."
        }, status=400)

    if Student.objects.filter(email=email).exists():
        return JsonResponse({
            "success": False,
            "message": "Email already registered."
        }, status=400)

    if Student.objects.filter(roll_number=roll_number).exists():
        return JsonResponse({
            "success": False,
            "message": "Roll number already registered."
        }, status=400)

    Student.objects.create(
        name=name,
        roll_number=roll_number,
        email=email,
        phone=phone,
        course=course,
        password=make_password(password)
    )

    return JsonResponse({
        "success": True,
        "message": "Student registered successfully."
    })


@require_POST
def teacher_register(request):
    name = request.POST.get("name", "").strip()
    email = request.POST.get("email", "").strip().lower()
    password = request.POST.get("password", "")

    if not all([name, email, password]):
        return JsonResponse({
            "success": False,
            "message": "All fields are required."
        }, status=400)

    if Teacher.objects.filter(email=email).exists():
        return JsonResponse({
            "success": False,
            "message": "Email already registered."
        }, status=400)

    Teacher.objects.create(
        name=name,
        email=email,
        password=make_password(password)
    )

    return JsonResponse({
        "success": True,
        "message": "Teacher registered successfully."
    })


@require_POST
def student_login(request):
    email = request.POST.get("email", "").strip().lower()
    password = request.POST.get("password", "")

    try:
        student = Student.objects.get(email=email)
    except Student.DoesNotExist:
        return JsonResponse({
            "success": False,
            "message": "Invalid email or password."
        }, status=401)

    if not check_password(password, student.password):
        return JsonResponse({
            "success": False,
            "message": "Invalid email or password."
        }, status=401)

    request.session["student_id"] = student.id

    return JsonResponse({
        "success": True,
        "message": "Student login successful.",
        "student": {
            "id": student.id,
            "name": student.name,
            "roll": student.roll_number,
            "email": student.email,
            "course": student.course
        }
    })


@require_POST
def teacher_login(request):
    name = request.POST.get("name", "").strip()
    password = request.POST.get("password", "")

    teachers = Teacher.objects.filter(name__iexact=name)

    for teacher in teachers:
        if check_password(password, teacher.password):

            request.session["teacher_id"] = teacher.id

            return JsonResponse({
                "success": True,
                "message": "Teacher login successful.",
                "teacher": {
                    "id": teacher.id,
                    "name": teacher.name,
                    "email": teacher.email
                }
            })

    return JsonResponse({
        "success": False,
        "message": "Invalid teacher name or password."
    }, status=401)


# =====================================
# TEACHER DASHBOARD VERIFICATION
# =====================================

@require_GET
def teacher_dashboard(request):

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

    return JsonResponse({
        "success": True,
        "teacher": {
            "id": teacher.id,
            "name": teacher.name,
            "email": teacher.email
        }
    })


# =====================================
# TEACHER LOGOUT
# =====================================

@require_POST
def teacher_logout(request):

    request.session.pop("teacher_id", None)

    return JsonResponse({
        "success": True,
        "message": "Teacher logged out successfully."
    })



# =====================================
# STUDENT LOGOUT
# =====================================

from django.http import JsonResponse
from django.views.decorators.http import require_POST


@require_POST
def student_logout(request):

    request.session.pop("student_id", None)

    return JsonResponse({
        "success": True,
        "message": "Student logged out successfully."
    })
