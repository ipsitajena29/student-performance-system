"""
Management command: python manage.py seed_data
Seeds the database with sample students, subjects, and exam results.
"""
import random
from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from students.models import Student, Subject, ExamResult


FIRST_NAMES_M = ['Arjun', 'Rahul', 'Vikram', 'Amit', 'Sanjay', 'Rohan', 'Nikhil', 'Karan', 'Deepak', 'Suresh']
FIRST_NAMES_F = ['Priya', 'Anjali', 'Neha', 'Divya', 'Pooja', 'Sneha', 'Riya', 'Kavya', 'Shreya', 'Ananya']
LAST_NAMES    = ['Sharma', 'Patel', 'Singh', 'Kumar', 'Verma', 'Gupta', 'Joshi', 'Rao', 'Mehta', 'Nair']

SUBJECTS_DATA = [
    ('Mathematics',       'MATH10', 100, '10A'),
    ('Science',           'SCI10',  100, '10A'),
    ('English',           'ENG10',  100, '10A'),
    ('Social Studies',    'SS10',   100, '10A'),
    ('Computer Science',  'CS10',   100, '10A'),
    ('Mathematics',       'MATH9',  100, '9A'),
    ('Science',           'SCI9',   100, '9A'),
    ('English',           'ENG9',   100, '9A'),
    ('Social Studies',    'SS9',    100, '9A'),
]

EXAM_TYPES = ['Unit Test 1', 'Unit Test 2', 'Mid Term', 'Pre Final', 'Final']
CLASSES    = [('10A', 'A'), ('10B', 'B'), ('9A', 'A'), ('9B', 'B')]


class Command(BaseCommand):
    help = 'Seed the database with sample data'

    def handle(self, *args, **kwargs):
        # Create superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            self.stdout.write(self.style.SUCCESS('Created admin user (admin / admin123)'))

        # Subjects
        subjects = []
        for name, code, marks, cls in SUBJECTS_DATA:
            subj, _ = Subject.objects.get_or_create(
                code=code,
                defaults={'name': name, 'max_marks': marks, 'class_name': cls, 'teacher': random.choice(LAST_NAMES) + ' Sir/Ma\'am'}
            )
            subjects.append(subj)
        self.stdout.write(f'  Created {len(subjects)} subjects')

        # Students
        created_students = 0
        sid = 1000
        for cls, section in CLASSES:
            genders = ['Male'] * 8 + ['Female'] * 8 + ['Other'] * 4
            random.shuffle(genders)
            for roll, gender in enumerate(genders, 1):
                sid += 1
                fn = random.choice(FIRST_NAMES_M if gender == 'Male' else FIRST_NAMES_F)
                ln = random.choice(LAST_NAMES)
                student_id = f'STU{sid}'
                dob = date(2007, 1, 1) + timedelta(days=random.randint(0, 730))
                Student.objects.get_or_create(
                    student_id=student_id,
                    defaults={
                        'first_name': fn,
                        'last_name':  ln,
                        'email':      f'{fn.lower()}.{ln.lower()}{sid}@school.edu',
                        'gender':     gender,
                        'date_of_birth': dob,
                        'class_name': cls,
                        'section':    section,
                        'roll_number': roll,
                        'parent_name': f'Mr./Mrs. {ln}',
                        'contact':    f'98{random.randint(10000000, 99999999)}',
                    }
                )
                created_students += 1
        self.stdout.write(f'  Created {created_students} students')

        # Results — per-student performance profile
        created_results = 0
        for student in Student.objects.all():
            cls_subjects = [s for s in subjects if s.class_name == student.class_name]
            if not cls_subjects:
                cls_subjects = subjects[:5]

            # Assign a base ability 40–95 so students vary meaningfully
            ability = random.randint(40, 95)

            for subj in cls_subjects:
                for i, exam_type in enumerate(EXAM_TYPES):
                    # Trend: scores improve over the year with some noise
                    trend     = i * 2
                    noise     = random.randint(-12, 12)
                    raw_score = min(100, max(0, ability + trend + noise))

                    exam_date = date(2024, 3 + i, random.randint(1, 28))
                    try:
                        ExamResult.objects.get_or_create(
                            student=student,
                            subject=subj,
                            exam_type=exam_type,
                            defaults={
                                'marks_obtained': raw_score,
                                'max_marks':      100,
                                'exam_date':      exam_date,
                                'remarks':        'Auto-generated',
                            }
                        )
                        created_results += 1
                    except Exception:
                        pass

        self.stdout.write(f'  Created {created_results} exam results')
        self.stdout.write(self.style.SUCCESS('\nSeeding complete! Login: admin / admin123'))
