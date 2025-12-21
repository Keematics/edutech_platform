"""
Account views for authentication and profile management
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from .forms import (
    UserLoginForm, LearnerRegistrationForm, TutorRegistrationForm,
    UserProfileForm, LearnerProfileForm, TutorProfileForm
)
from .models import User, TutorProfile
from .decorators import learner_required, tutor_required
from courses.models import Enrollment, ProfessionalCertification, Certificate


def user_login(request):
    """Handle user login"""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard_redirect')
    
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.first_name or user.username}!')
                return redirect('accounts:dashboard_redirect')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = UserLoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})


def register_learner(request):
    """Handle learner registration"""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard_redirect')
    
    if request.method == 'POST':
        form = LearnerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful! Welcome to EduTech Platform.')
            return redirect('accounts:learner_dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field.replace("_", " ").title()}: {error}')
    else:
        form = LearnerRegistrationForm()
    
    return render(request, 'accounts/register_learner.html', {'form': form})


def register_tutor(request):
    """Handle tutor registration"""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard_redirect')
    
    if request.method == 'POST':
        form = TutorRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.info(request, 'Registration successful! Your account is pending approval from the admin.')
            return redirect('accounts:tutor_dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field.replace("_", " ").title()}: {error}')
    else:
        form = TutorRegistrationForm()
    
    return render(request, 'accounts/register_tutor.html', {'form': form})


@login_required
def user_logout(request):
    """Handle user logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('landing')


@login_required
def dashboard_redirect(request):
    """Redirect to appropriate dashboard based on user type"""
    if request.user.user_type == 'learner':
        return redirect('accounts:learner_dashboard')
    elif request.user.user_type == 'tutor':
        return redirect('accounts:tutor_dashboard')
    else:
        messages.error(request, 'Invalid user type.')
        return redirect('landing')


@login_required
@learner_required
def learner_dashboard(request):
    """Learner dashboard view"""
    enrollments = Enrollment.objects.filter(
        learner=request.user,
        is_active=True
    ).select_related('certification')
    
    # Get progress for each enrollment
    enrollment_data = []
    for enrollment in enrollments:
        progress = enrollment.get_progress_percentage()
        enrollment_data.append({
            'enrollment': enrollment,
            'progress': progress,
            'is_completed': enrollment.is_completed()
        })
    
    # Get available certifications
    enrolled_cert_ids = enrollments.values_list('certification_id', flat=True)
    available_certifications = ProfessionalCertification.objects.filter(
        is_published=True
    ).exclude(
        id__in=enrolled_cert_ids
    ).annotate(
        enrolled_count=Count('enrollments', filter=Q(enrollments__is_active=True))
    )[:6]
    
    # Get completed certificates
    certificates = Certificate.objects.filter(
        enrollment__learner=request.user
    ).select_related('enrollment__certification')
    
    context = {
        'enrollment_data': enrollment_data,
        'available_certifications': available_certifications,
        'certificates': certificates,
        'total_enrollments': enrollments.count(),
        'completed_certifications': certificates.count(),
    }
    
    return render(request, 'accounts/learner_dashboard.html', context)


@login_required
@tutor_required
def tutor_dashboard(request):
    """Tutor dashboard view"""
    is_approved = hasattr(request.user, 'tutor_profile') and request.user.tutor_profile.is_approved
    
    if is_approved:
        certifications = ProfessionalCertification.objects.filter(
            tutor=request.user
        ).annotate(
            total_courses=Count('courses'),
            enrolled_count=Count('enrollments', filter=Q(enrollments__is_active=True))
        )
        
        total_students = Enrollment.objects.filter(
            certification__tutor=request.user,
            is_active=True
        ).values('learner').distinct().count()
        
        context = {
            'is_approved': True,
            'certifications': certifications,
            'total_certifications': certifications.count(),
            'total_students': total_students,
        }
    else:
        context = {
            'is_approved': False,
            'tutor_profile': getattr(request.user, 'tutor_profile', None)
        }
    
    return render(request, 'accounts/tutor_dashboard.html', context)


@login_required
def profile_view(request):
    user = request.user

    if request.method == 'POST':
        form_type = request.POST.get('form_type')

        if form_type == 'user_form':
            user_form = UserProfileForm(request.POST, request.FILES, instance=user)

            if user_form.is_valid():
                user_form.save()
                messages.success(request, 'Personal information updated successfully!')
                return redirect('accounts:profile')

            profile_form = (
                LearnerProfileForm(instance=user.learner_profile)
                if user.user_type == 'learner'
                else TutorProfileForm(instance=user.tutor_profile)
            )

        elif form_type == 'profile_form':
            user_form = UserProfileForm(instance=user)

            profile_form = (
                LearnerProfileForm(request.POST, instance=user.learner_profile)
                if user.user_type == 'learner'
                else TutorProfileForm(request.POST, instance=user.tutor_profile)
            )

            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, 'Profile information updated successfully!')
                return redirect('accounts:profile')

        else:
            messages.error(request, 'Invalid form submission.')

    else:
        user_form = UserProfileForm(instance=user)
        profile_form = (
            LearnerProfileForm(instance=user.learner_profile)
            if user.user_type == 'learner'
            else TutorProfileForm(instance=user.tutor_profile)
        )

    return render(request, 'accounts/profile.html', {
        'user_form': user_form,
        'profile_form': profile_form
    })