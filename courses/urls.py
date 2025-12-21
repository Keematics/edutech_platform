"""
URL configuration for courses app
"""
from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    # Certification browsing (public)
    path('certifications/', views.certification_list, name='certification_list'),
    path('certifications/<uuid:pk>/', views.certification_detail, name='certification_detail'),
    
    # Tutor - Certification Management
    path('tutor/certifications/create/', views.create_certification, name='create_certification'),
    path('tutor/certifications/<uuid:pk>/', views.manage_certification, name='manage_certification'),
    path('tutor/certifications/<uuid:pk>/edit/', views.edit_certification, name='edit_certification'),
    path('tutor/certifications/<uuid:pk>/delete/', views.delete_certification, name='delete_certification'),
    
    # Tutor - Course Management
    path('tutor/certifications/<uuid:certification_pk>/courses/create/', views.create_course, name='create_course'),
    path('tutor/courses/<uuid:pk>/', views.manage_course, name='manage_course'),
    path('tutor/courses/<uuid:pk>/edit/', views.edit_course, name='edit_course'),
    path('tutor/courses/<uuid:pk>/delete/', views.delete_course, name='delete_course'),
    
    # Tutor - Module Management
    path('tutor/courses/<uuid:course_pk>/modules/create/', views.create_module, name='create_module'),
    path('tutor/modules/<uuid:pk>/edit/', views.edit_module, name='edit_module'),
    path('tutor/modules/<uuid:module_pk>/reset-assessment/', views.reset_assessment_for_all, name='reset_assessment_for_all'),
    path('tutor/modules/<uuid:pk>/delete/', views.delete_module, name='delete_module'),
    
    # Tutor - Question Management
    path('tutor/modules/<uuid:pk>/questions/', views.manage_module_questions, name='manage_module_questions'),
    path('tutor/modules/<uuid:module_pk>/questions/create/', views.create_question, name='create_question'),
    path('tutor/questions/<uuid:pk>/edit/', views.edit_question, name='edit_question'),
    path('tutor/questions/<uuid:pk>/delete/', views.delete_question, name='delete_question'),
    
    # Learner - Enrollment
    path('enroll/<uuid:pk>/', views.enroll_certification, name='enroll_certification'),
    path('my-learning/<uuid:enrollment_id>/', views.my_learning, name='my_learning'),
    
    # Learner - Module Learning
    path('my-learning/<uuid:enrollment_id>/modules/<uuid:module_pk>/', views.view_module, name='view_module'),
    path('my-learning/<uuid:enrollment_id>/modules/<uuid:module_pk>/mark-module/', views.mark_module_completed, name='mark_module_completed'),
    path('my-learning/<uuid:enrollment_id>/modules/<uuid:module_pk>/submit-assessment/', views.submit_assessment, name='submit_assessment'),
    
    # Learner - Achievements
    path('achievements/', views.achievements, name='achievements'),
    path('certificates/<uuid:certificate_id>/', views.view_certificate, name='view_certificate'),
]