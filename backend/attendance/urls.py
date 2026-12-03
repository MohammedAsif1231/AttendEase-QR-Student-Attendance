
from django.urls import path
from . import views

urlpatterns = [
    path('generate-qr/', views.generate_qr, name='generate_qr'),
    path('mark-attendance/', views.mark_attendance, name='mark_attendance'),

    path('my-attendance/', views.student_my_attendance, name='student_my_attendance'),
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),

    path('teacher-attendance/', views.teacher_attendance_list, name='teacher_attendance_list'),
    path('teacher-dashboard-stats/', views.teacher_dashboard_stats, name='teacher_dashboard_stats'),

    path('create-class/', views.create_teacher_class, name='create_teacher_class'),
    path('teacher-classes/', views.teacher_classes, name='teacher_classes'),
    path('available-students/', views.available_students, name='available_students'),
    path('add-students/', views.add_students_to_class, name='add_students_to_class'),
    path('class-students/', views.class_students, name='class_students'),

    path('create-schedule/', views.create_class_schedule, name='create_class_schedule'),
    path('teacher-schedules/', views.teacher_schedules, name='teacher_schedules'),
    path('complete-class/', views.complete_class, name='complete_class'),
]
