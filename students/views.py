import json
import csv
import io
from collections import defaultdict

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Avg, Count, Max, Min, Q

from .models import Student, Subject, ExamResult, Attendance
from .forms import StudentForm, SubjectForm, ExamResultForm, CSVUploadForm, FilterForm


# ─── Dashboard ───────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    total_students  = Student.objects.filter(is_active=True).count()
    total_subjects  = Subject.objects.count()
    total_results   = ExamResult.objects.count()
    classes         = Student.objects.filter(is_active=True).values_list('class_name', flat=True).distinct()

    avg_score = 0
    all_results = ExamResult.objects.all()
    if all_results.exists():
        total_pct = sum(r.percentage for r in all_results)
        avg_score = round(total_pct / all_results.count(), 2)

    grade_counts = defaultdict(int)
    for r in all_results:
        grade_counts[r.grade] += 1

    top_students = sorted(
        Student.objects.filter(is_active=True),
        key=lambda s: s.average_score(),
        reverse=True
    )[:5]

    recent_results = ExamResult.objects.select_related('student', 'subject').order_by('-created_at')[:10]

    pass_count = sum(1 for r in all_results if r.percentage >= 50)
    fail_count = all_results.count() - pass_count

    context = {
        'total_students': total_students,
        'total_subjects': total_subjects,
        'total_results':  total_results,
        'avg_score':      avg_score,
        'classes':        classes,
        'top_students':   top_students,
        'recent_results': recent_results,
        'pass_count':     pass_count,
        'fail_count':     fail_count,
        'grade_counts':   dict(grade_counts),
    }
    return render(request, 'students/dashboard.html', context)


# ─── Students ────────────────────────────────────────────────────────────────

@login_required
def student_list(request):
    query      = request.GET.get('q', '')
    class_name = request.GET.get('class_name', '')
    gender     = request.GET.get('gender', '')

    students = Student.objects.filter(is_active=True)
    if query:
        students = students.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)  |
            Q(student_id__icontains=query) |
            Q(email__icontains=query)
        )
    if class_name:
        students = students.filter(class_name=class_name)
    if gender:
        students = students.filter(gender=gender)

    classes = Student.objects.values_list('class_name', flat=True).distinct()
    context = {
        'students':   students,
        'classes':    classes,
        'query':      query,
        'class_name': class_name,
        'gender':     gender,
    }
    return render(request, 'students/student_list.html', context)


@login_required
def add_student(request):
    form = StudentForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Student added successfully!')
        return redirect('student_list')
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Add Student'})


@login_required
def edit_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    form = StudentForm(request.POST or None, request.FILES or None, instance=student)
    if form.is_valid():
        form.save()
        messages.success(request, 'Student updated successfully!')
        return redirect('student_detail', pk=pk)
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Edit Student', 'student': student})


@login_required
def delete_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.is_active = False
        student.save()
        messages.success(request, f'Student {student.full_name()} removed.')
        return redirect('student_list')
    return render(request, 'students/confirm_delete.html', {'object': student, 'type': 'Student'})


@login_required
def student_detail(request, pk):
    student  = get_object_or_404(Student, pk=pk)
    results  = ExamResult.objects.filter(student=student).select_related('subject').order_by('-exam_date')
    subjects = Subject.objects.filter(class_name=student.class_name)

    subject_avgs = {}
    for subj in subjects:
        subj_results = results.filter(subject=subj)
        if subj_results.exists():
            subject_avgs[subj.name] = round(
                sum(r.percentage for r in subj_results) / subj_results.count(), 2
            )

    exam_types     = ExamResult.EXAM_TYPES
    exam_type_data = {}
    for et, _ in exam_types:
        et_results = results.filter(exam_type=et)
        if et_results.exists():
            exam_type_data[et] = round(
                sum(r.percentage for r in et_results) / et_results.count(), 2
            )

    attendance_pct = 0
    att_records = Attendance.objects.filter(student=student)
    if att_records.exists():
        present = att_records.filter(is_present=True).count()
        attendance_pct = round((present / att_records.count()) * 100, 2)

    context = {
        'student':        student,
        'results':        results,
        'subject_avgs':   subject_avgs,
        'exam_type_data': exam_type_data,
        'attendance_pct': attendance_pct,
        'rank':           student.rank_in_class(),
    }
    return render(request, 'students/student_detail.html', context)


# ─── Subjects ────────────────────────────────────────────────────────────────

@login_required
def subject_list(request):
    subjects = Subject.objects.all()
    form     = SubjectForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Subject added!')
        return redirect('subject_list')
    return render(request, 'students/subject_list.html', {'subjects': subjects, 'form': form})


@login_required
def add_subject(request):
    form = SubjectForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Subject added!')
        return redirect('subject_list')
    return render(request, 'students/subject_form.html', {'form': form})


@login_required
def delete_subject(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        subject.delete()
        messages.success(request, 'Subject deleted.')
        return redirect('subject_list')
    return render(request, 'students/confirm_delete.html', {'object': subject, 'type': 'Subject'})


# ─── Results ─────────────────────────────────────────────────────────────────

@login_required
def result_list(request):
    results    = ExamResult.objects.select_related('student', 'subject').order_by('-exam_date')
    class_name = request.GET.get('class_name', '')
    exam_type  = request.GET.get('exam_type', '')
    subject_id = request.GET.get('subject', '')

    if class_name:
        results = results.filter(student__class_name=class_name)
    if exam_type:
        results = results.filter(exam_type=exam_type)
    if subject_id:
        results = results.filter(subject_id=subject_id)

    classes   = Student.objects.values_list('class_name', flat=True).distinct()
    subjects  = Subject.objects.all()
    exam_types = ExamResult.EXAM_TYPES

    context = {
        'results':    results,
        'classes':    classes,
        'subjects':   subjects,
        'exam_types': exam_types,
        'class_name': class_name,
        'exam_type':  exam_type,
        'subject_id': subject_id,
    }
    return render(request, 'students/result_list.html', context)


@login_required
def add_result(request):
    form = ExamResultForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Result added successfully!')
        return redirect('result_list')
    return render(request, 'students/result_form.html', {'form': form, 'title': 'Add Result'})


@login_required
def delete_result(request, pk):
    result = get_object_or_404(ExamResult, pk=pk)
    if request.method == 'POST':
        result.delete()
        messages.success(request, 'Result deleted.')
        return redirect('result_list')
    return render(request, 'students/confirm_delete.html', {'object': result, 'type': 'Result'})


# ─── Analysis ────────────────────────────────────────────────────────────────

@login_required
def analysis(request):
    students  = Student.objects.filter(is_active=True)
    subjects  = Subject.objects.all()
    classes   = students.values_list('class_name', flat=True).distinct()

    subject_stats = []
    for subj in subjects:
        subj_results = ExamResult.objects.filter(subject=subj)
        if subj_results.exists():
            scores = [r.percentage for r in subj_results]
            subject_stats.append({
                'subject':  subj.name,
                'avg':      round(sum(scores) / len(scores), 2),
                'max':      round(max(scores), 2),
                'min':      round(min(scores), 2),
                'pass_pct': round(sum(1 for s in scores if s >= 50) / len(scores) * 100, 2),
            })

    class_stats = []
    for cls in classes:
        cls_students = students.filter(class_name=cls)
        avgs = [s.average_score() for s in cls_students if s.average_score() > 0]
        if avgs:
            class_stats.append({
                'class': cls,
                'avg':   round(sum(avgs) / len(avgs), 2),
                'count': len(cls_students),
            })

    context = {
        'subject_stats': subject_stats,
        'class_stats':   class_stats,
        'classes':       classes,
    }
    return render(request, 'students/analysis.html', context)


@login_required
def class_analysis(request):
    class_name = request.GET.get('class_name', '')
    students   = Student.objects.filter(is_active=True)
    if class_name:
        students = students.filter(class_name=class_name)

    classes = Student.objects.values_list('class_name', flat=True).distinct()
    student_data = []
    for s in students:
        student_data.append({
            'name':    s.full_name(),
            'id':      s.student_id,
            'avg':     s.average_score(),
            'grade':   s.overall_grade(),
            'pk':      s.pk,
        })
    student_data.sort(key=lambda x: x['avg'], reverse=True)

    context = {
        'student_data': student_data,
        'classes':      classes,
        'selected':     class_name,
    }
    return render(request, 'students/class_analysis.html', context)


# ─── CSV Upload ───────────────────────────────────────────────────────────────

@login_required
def upload_data(request):
    form = CSVUploadForm(request.POST or None, request.FILES or None)
    sample_students_csv = (
        "student_id,first_name,last_name,email,gender,class_name,section,roll_number\n"
        "STU001,Alice,Johnson,alice@example.com,Female,10A,A,1\n"
        "STU002,Bob,Smith,bob@example.com,Male,10A,A,2\n"
    )
    sample_results_csv = (
        "student_id,subject_code,exam_type,exam_date,marks_obtained,max_marks\n"
        "STU001,MATH10,Final,2024-03-15,85,100\n"
        "STU001,SCI10,Final,2024-03-16,90,100\n"
    )

    if request.method == 'POST' and form.is_valid():
        upload_type = form.cleaned_data['upload_type']
        csv_file    = request.FILES['csv_file']

        try:
            decoded = csv_file.read().decode('utf-8')
            reader  = csv.DictReader(io.StringIO(decoded))
            count   = 0

            if upload_type == 'students':
                for row in reader:
                    Student.objects.update_or_create(
                        student_id=row.get('student_id', '').strip(),
                        defaults={
                            'first_name':  row.get('first_name', '').strip(),
                            'last_name':   row.get('last_name', '').strip(),
                            'email':       row.get('email', '').strip(),
                            'gender':      row.get('gender', 'Other').strip(),
                            'class_name':  row.get('class_name', '').strip(),
                            'section':     row.get('section', '').strip(),
                            'roll_number': int(row.get('roll_number', 0) or 0),
                        }
                    )
                    count += 1

            elif upload_type == 'results':
                for row in reader:
                    try:
                        student = Student.objects.get(student_id=row.get('student_id', '').strip())
                        subject = Subject.objects.get(code=row.get('subject_code', '').strip())
                        ExamResult.objects.update_or_create(
                            student=student,
                            subject=subject,
                            exam_type=row.get('exam_type', '').strip(),
                            defaults={
                                'exam_date':      row.get('exam_date', '2024-01-01').strip(),
                                'marks_obtained': float(row.get('marks_obtained', 0)),
                                'max_marks':      float(row.get('max_marks', 100)),
                            }
                        )
                        count += 1
                    except (Student.DoesNotExist, Subject.DoesNotExist):
                        continue

            elif upload_type == 'subjects':
                for row in reader:
                    Subject.objects.update_or_create(
                        code=row.get('code', '').strip(),
                        defaults={
                            'name':       row.get('name', '').strip(),
                            'max_marks':  int(row.get('max_marks', 100) or 100),
                            'class_name': row.get('class_name', '').strip(),
                            'teacher':    row.get('teacher', '').strip(),
                        }
                    )
                    count += 1

            messages.success(request, f'Successfully imported {count} {upload_type}!')
            return redirect('dashboard')

        except Exception as e:
            messages.error(request, f'Error processing file: {str(e)}')

    context = {
        'form':                form,
        'sample_students_csv': sample_students_csv,
        'sample_results_csv':  sample_results_csv,
    }
    return render(request, 'students/upload.html', context)


# ─── JSON API endpoints for Chart.js ─────────────────────────────────────────

@login_required
def api_grade_dist(request):
    grade_order = ['A+', 'A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'C-', 'D', 'F']
    counts = {g: 0 for g in grade_order}
    for r in ExamResult.objects.all():
        if r.grade in counts:
            counts[r.grade] += 1
    return JsonResponse({'labels': grade_order, 'data': [counts[g] for g in grade_order]})


@login_required
def api_subject_avg(request):
    subjects = Subject.objects.all()
    labels, avgs = [], []
    for subj in subjects:
        res = ExamResult.objects.filter(subject=subj)
        if res.exists():
            labels.append(subj.name)
            avgs.append(round(sum(r.percentage for r in res) / res.count(), 2))
    return JsonResponse({'labels': labels, 'data': avgs})


@login_required
def api_class_performance(request):
    classes = Student.objects.filter(is_active=True).values_list('class_name', flat=True).distinct()
    labels, avgs = [], []
    for cls in classes:
        students = Student.objects.filter(class_name=cls, is_active=True)
        scores = [s.average_score() for s in students if s.average_score() > 0]
        if scores:
            labels.append(cls)
            avgs.append(round(sum(scores) / len(scores), 2))
    return JsonResponse({'labels': labels, 'data': avgs})


@login_required
def api_student_chart(request, pk):
    student  = get_object_or_404(Student, pk=pk)
    results  = ExamResult.objects.filter(student=student).select_related('subject')
    subjects = {}
    for r in results:
        name = r.subject.name
        if name not in subjects:
            subjects[name] = []
        subjects[name].append(r.percentage)
    labels = list(subjects.keys())
    avgs   = [round(sum(v) / len(v), 2) for v in subjects.values()]
    return JsonResponse({'labels': labels, 'data': avgs})


@login_required
def api_top_students(request):
    students    = Student.objects.filter(is_active=True)
    top         = sorted(students, key=lambda s: s.average_score(), reverse=True)[:10]
    labels      = [s.full_name() for s in top]
    data        = [s.average_score() for s in top]
    return JsonResponse({'labels': labels, 'data': data})


@login_required
def api_exam_trend(request):
    exam_order = ['Unit Test 1', 'Unit Test 2', 'Mid Term', 'Pre Final', 'Final']
    labels, avgs = [], []
    for et in exam_order:
        res = ExamResult.objects.filter(exam_type=et)
        if res.exists():
            labels.append(et)
            avgs.append(round(sum(r.percentage for r in res) / res.count(), 2))
    return JsonResponse({'labels': labels, 'data': avgs})
