"""
Custom decorators for access control
"""
from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps


def learner_required(view_func):
    """Decorator to ensure only learners can access the view"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please log in to access this page.')
            return redirect('accounts:login')
        
        if request.user.user_type != 'learner':
            messages.error(request, 'This page is only accessible to learners.')
            return redirect('accounts:dashboard_redirect')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def tutor_required(view_func):
    """Decorator to ensure only tutors can access the view"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please log in to access this page.')
            return redirect('accounts:login')
        
        if request.user.user_type != 'tutor':
            messages.error(request, 'This page is only accessible to tutors.')
            return redirect('accounts:dashboard_redirect')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def approved_tutor_required(view_func):
    """Decorator to ensure only approved tutors can access the view"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please log in to access this page.')
            return redirect('accounts:login')
        
        if request.user.user_type != 'tutor':
            messages.error(request, 'This page is only accessible to tutors.')
            return redirect('accounts:dashboard_redirect')
        
        if not hasattr(request.user, 'tutor_profile') or not request.user.tutor_profile.is_approved:
            messages.warning(request, 'Your tutor account is pending approval. You cannot create content yet.')
            return redirect('accounts:tutor_dashboard')
        
        return view_func(request, *args, **kwargs)
    return wrapper