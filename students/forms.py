from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import Student, Subject, ExamResult, Attendance


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'student_id', 'first_name', 'last_name', 'email', 'gender',
            'date_of_birth', 'class_name', 'section', 'roll_number',
            'parent_name', 'contact', 'address', 'photo', 'is_active'
        ]
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ['name', 'code', 'max_marks', 'class_name', 'teacher']


class ExamResultForm(forms.ModelForm):
    class Meta:
        model = ExamResult
        fields = ['student', 'subject', 'exam_type', 'exam_date', 'marks_obtained', 'max_marks', 'remarks']
        widgets = {
            'exam_date': forms.DateInput(attrs={'type': 'date'}),
            'remarks': forms.Textarea(attrs={'rows': 2}),
        }


class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['student', 'date', 'is_present', 'subject', 'remarks']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'})}


class CSVUploadForm(forms.Form):
    UPLOAD_TYPE_CHOICES = [
        ('students',  'Students'),
        ('results',   'Exam Results'),
        ('subjects',  'Subjects'),
    ]
    csv_file    = forms.FileField(
        label='Select CSV File',
        help_text='Accepted: .csv or .xlsx'
    )
    upload_type = forms.ChoiceField(choices=UPLOAD_TYPE_CHOICES)


class FilterForm(forms.Form):
    class_name = forms.CharField(required=False, label='Class')
    exam_type  = forms.ChoiceField(
        required=False,
        choices=[('', 'All')] + ExamResult.EXAM_TYPES,
    )
    subject    = forms.ModelChoiceField(
        queryset=Subject.objects.all(),
        required=False,
        empty_label='All Subjects'
    )
