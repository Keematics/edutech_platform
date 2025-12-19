"""
URL configuration for accounts app
"""
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # Authentication
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('register/learner/', views.register_learner, name='register_learner'),
    path('register/tutor/', views.register_tutor, name='register_tutor'),
    
    # Dashboard
    path('dashboard/', views.dashboard_redirect, name='dashboard_redirect'),
    path('dashboard/learner/', views.learner_dashboard, name='learner_dashboard'),
    path('dashboard/tutor/', views.tutor_dashboard, name='tutor_dashboard'),
    
    # Profile
    path('profile/', views.profile_view, name='profile'),
]