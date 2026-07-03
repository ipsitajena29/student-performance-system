from django.urls import path
from . import views

urlpatterns = [
    path('',                              views.dashboard,           name='dashboard'),
    path('students/',                     views.student_list,        name='student_list'),
    path('students/add/',                 views.add_student,         name='add_student'),
    path('students/<int:pk>/',            views.student_detail,      name='student_detail'),
    path('students/<int:pk>/edit/',       views.edit_student,        name='edit_student'),
    path('students/<int:pk>/delete/',     views.delete_student,      name='delete_student'),
    path('subjects/',                     views.subject_list,        name='subject_list'),
    path('subjects/add/',                 views.add_subject,         name='add_subject'),
    path('subjects/<int:pk>/delete/',     views.delete_subject,      name='delete_subject'),
    path('results/',                      views.result_list,         name='result_list'),
    path('results/add/',                  views.add_result,          name='add_result'),
    path('results/<int:pk>/delete/',      views.delete_result,       name='delete_result'),
    path('analysis/',                     views.analysis,            name='analysis'),
    path('analysis/class/',              views.class_analysis,       name='class_analysis'),
    path('upload/',                       views.upload_data,         name='upload_data'),
    path('api/chart/grade-dist/',         views.api_grade_dist,      name='api_grade_dist'),
    path('api/chart/subject-avg/',        views.api_subject_avg,     name='api_subject_avg'),
    path('api/chart/class-performance/',  views.api_class_performance,name='api_class_performance'),
    path('api/chart/student/<int:pk>/',   views.api_student_chart,   name='api_student_chart'),
    path('api/chart/top-students/',       views.api_top_students,    name='api_top_students'),
    path('api/chart/exam-trend/',         views.api_exam_trend,      name='api_exam_trend'),
]
