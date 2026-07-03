from django.contrib import admin
from .models import Student, Subject, ExamResult, Attendance


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display  = ('student_id', 'full_name', 'class_name', 'section', 'gender', 'email', 'is_active')
    list_filter   = ('class_name', 'gender', 'is_active')
    search_fields = ('student_id', 'first_name', 'last_name', 'email')
    ordering      = ('class_name', 'roll_number')


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display  = ('name', 'code', 'class_name', 'max_marks', 'teacher')
    list_filter   = ('class_name',)
    search_fields = ('name', 'code')


@admin.register(ExamResult)
class ExamResultAdmin(admin.ModelAdmin):
    list_display  = ('student', 'subject', 'exam_type', 'marks_obtained', 'max_marks', 'grade', 'exam_date')
    list_filter   = ('exam_type', 'grade', 'subject', 'exam_date')
    search_fields = ('student__first_name', 'student__last_name', 'student__student_id')


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display  = ('student', 'date', 'is_present', 'subject')
    list_filter   = ('is_present', 'date', 'subject')
    search_fields = ('student__first_name', 'student__last_name')
