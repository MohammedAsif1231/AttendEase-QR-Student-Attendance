from django.urls import path
from . import views

urlpatterns = [
    path('csrf/', views.get_csrf_token, name='csrf'),

    path('student/register/', views.student_register, name='student_register'),
    path('student/login/', views.student_login, name='student_login'),

    path('teacher/register/', views.teacher_register, name='teacher_register'),
    path('teacher/login/', views.teacher_login, name='teacher_login'),

    path('teacher/me/', views.teacher_dashboard, name='teacher_dashboard'),
    path('teacher/logout/', views.teacher_logout, name='teacher_logout'),

    path(
    'student/logout/',
    views.student_logout,
    name='student_logout'
),
]