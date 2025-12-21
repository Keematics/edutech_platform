"""
Course views for tutors and learners
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Q, Prefetch
from datetime import timedelta
from django.http import JsonResponse


from accounts.decorators import approved_tutor_required, learner_required
from .models import (
    ProfessionalCertification, Course, Module, Question, Choice,
    Enrollment, CourseProgress, ModuleProgress, AssessmentAttempt, Certificate
)
from .forms import (
    ProfessionalCertificationForm, CourseForm, ModuleForm,
    QuestionForm, ChoiceFormSet
)
from .utils import generate_certificate, send_certificate_email

# =============================================================================
# TUTOR VIEWS - Course Management
# =============================================================================

@login_required
@approved_tutor_required
def create_certification(request):
    """Create a new professional certification"""
    if request.method == 'POST':
        form = ProfessionalCertificationForm(request.POST, request.FILES)
        if form.is_valid():
            certification = form.save(commit=False)
            certification.tutor = request.user
            certification.save()
            messages.success(request, 'Professional certification created successfully!')
            return redirect('courses:manage_certification', pk=certification.pk)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = ProfessionalCertificationForm()
    
    return render(request, 'courses/create_certification.html', {'form': form})


@login_required
@approved_tutor_required
def manage_certification(request, pk):
    """Manage a specific certification and its courses"""
    certification = get_object_or_404(
        ProfessionalCertification, 
        pk=pk, 
        tutor=request.user
    )
    total_completed_certifications = certification.enrollments.filter(completed_at__isnull=False).count()
    
    courses = certification.courses.all().prefetch_related('modules')
    
    context = {
        'certification': certification,
        'total_completed_certifications': total_completed_certifications,
        'courses': courses,
    }
    
    return render(request, 'courses/manage_certification.html', context)


@login_required
@approved_tutor_required
def edit_certification(request, pk):
    """Edit an existing certification"""
    certification = get_object_or_404(
        ProfessionalCertification, 
        pk=pk, 
        tutor=request.user
    )
    
    if request.method == 'POST':
        form = ProfessionalCertificationForm(request.POST, request.FILES, instance=certification)
        if form.is_valid():
            form.save()
            messages.success(request, 'Certification updated successfully!')
            return redirect('courses:manage_certification', pk=certification.pk)
    else:
        form = ProfessionalCertificationForm(instance=certification)
    
    return render(request, 'courses/edit_certification.html', {
        'form': form,
        'certification': certification
    })


@login_required
@approved_tutor_required
def delete_certification(request, pk):
    """Delete a certification"""
    certification = get_object_or_404(
        ProfessionalCertification, 
        pk=pk, 
        tutor=request.user
    )
    
    if request.method == 'POST':
        certification.delete()
        messages.success(request, 'Certification deleted successfully!')
        return redirect('accounts:tutor_dashboard')
    
    return render(request, 'courses/delete_certification.html', {
        'certification': certification
    })


@login_required
@approved_tutor_required
def create_course(request, certification_pk):
    """Create a new course under a certification"""
    certification = get_object_or_404(
        ProfessionalCertification, 
        pk=certification_pk, 
        tutor=request.user
    )
    
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.certification = certification
            course.save()
            messages.success(request, 'Course created successfully!')
            return redirect('courses:manage_course', pk=course.pk)
    else:
        # Auto-set order to next available
        next_order = certification.courses.count()
        form = CourseForm(initial={'order': next_order})
    
    return render(request, 'courses/create_course.html', {
        'form': form,
        'certification': certification
    })


@login_required
@approved_tutor_required
def manage_course(request, pk):
    """Manage a specific course and its modules"""
    course = get_object_or_404(Course, pk=pk)
    
    # Verify ownership
    if course.certification.tutor != request.user:
        messages.error(request, 'You do not have permission to manage this course.')
        return redirect('accounts:tutor_dashboard')
    
    modules = course.modules.all().prefetch_related('questions__choices')
    
    context = {
        'course': course,
        'modules': modules,
        'certification': course.certification,
    }
    
    return render(request, 'courses/manage_course.html', context)


@login_required
@approved_tutor_required
def edit_course(request, pk):
    """Edit an existing course"""
    course = get_object_or_404(Course, pk=pk)
    
    if course.certification.tutor != request.user:
        messages.error(request, 'You do not have permission to edit this course.')
        return redirect('accounts:tutor_dashboard')
    
    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, 'Course updated successfully!')
            return redirect('courses:manage_course', pk=course.pk)
    else:
        form = CourseForm(instance=course)
    
    return render(request, 'courses/edit_course.html', {
        'form': form,
        'course': course
    })


@login_required
@approved_tutor_required
def delete_course(request, pk):
    """Delete a course"""
    course = get_object_or_404(Course, pk=pk)
    certification_pk = course.certification.pk
    
    if course.certification.tutor != request.user:
        messages.error(request, 'You do not have permission to delete this course.')
        return redirect('accounts:tutor_dashboard')
    
    if request.method == 'POST':
        course.delete()
        messages.success(request, 'Course deleted successfully!')
        return redirect('courses:manage_certification', pk=certification_pk)
    
    return render(request, 'courses/delete_course.html', {'course': course})


@login_required
@approved_tutor_required
def create_module(request, course_pk):
    """Create a new module under a course"""
    course = get_object_or_404(Course, pk=course_pk)
    
    if course.certification.tutor != request.user:
        messages.error(request, 'You do not have permission to create modules for this course.')
        return redirect('accounts:tutor_dashboard')
    
    if request.method == 'POST':
        form = ModuleForm(request.POST, request.FILES)
        if form.is_valid():
            module = form.save(commit=False)
            module.course = course
            module.save()
            
            if module.is_assessment:
                messages.success(request, 'Assessment module created! Now add questions.')
                return redirect('courses:manage_module_questions', pk=module.pk)
            else:
                messages.success(request, 'Module created successfully!')
                return redirect('courses:manage_course', pk=course.pk)
    else:
        next_order = course.modules.count()
        form = ModuleForm(initial={'order': next_order})
    
    return render(request, 'courses/create_module.html', {
        'form': form,
        'course': course
    })


@login_required
@approved_tutor_required
def edit_module(request, pk):
    """Edit an existing module"""
    module = get_object_or_404(Module, pk=pk)
    
    if module.course.certification.tutor != request.user:
        messages.error(request, 'You do not have permission to edit this module.')
        return redirect('accounts:tutor_dashboard')
    
    if request.method == 'POST':
        form = ModuleForm(request.POST, request.FILES, instance=module)
        if form.is_valid():
            form.save()
            messages.success(request, 'Module updated successfully!')
            return redirect('courses:manage_course', pk=module.course.pk)
    else:
        form = ModuleForm(instance=module)
    
    return render(request, 'courses/edit_module.html', {
        'form': form,
        'module': module
    })


@login_required
@approved_tutor_required
def delete_module(request, pk):
    """Delete a module"""
    module = get_object_or_404(Module, pk=pk)
    course_pk = module.course.pk
    
    if module.course.certification.tutor != request.user:
        messages.error(request, 'You do not have permission to delete this module.')
        return redirect('accounts:tutor_dashboard')
    
    if request.method == 'POST':
        module.delete()
        messages.success(request, 'Module deleted successfully!')
        return redirect('courses:manage_course', pk=course_pk)
    
    return render(request, 'courses/delete_module.html', {'module': module})


# =============================================================================
# QUESTION MANAGEMENT VIEWS
# =============================================================================

@login_required
@approved_tutor_required
def manage_module_questions(request, pk):
    """Manage questions for an assessment module"""
    module = get_object_or_404(Module, pk=pk, is_assessment=True)
    
    if module.course.certification.tutor != request.user:
        messages.error(request, 'You do not have permission to manage questions for this module.')
        return redirect('accounts:tutor_dashboard')
    
    questions = module.questions.all().prefetch_related('choices')
    # Get count of learners who have completed this assessment
    completed_count = ModuleProgress.objects.filter(
        module=module,
        is_completed=True
    ).count()
    
    context = {
        'module': module,
        'questions': questions,
        'completed_count': completed_count,
    }
    
    return render(request, 'courses/manage_questions.html', context)


@login_required
@approved_tutor_required
def create_question(request, module_pk):
    """Create a question with choices for an assessment"""
    module = get_object_or_404(Module, pk=module_pk, is_assessment=True)
    
    if module.course.certification.tutor != request.user:
        messages.error(request, 'You do not have permission to create questions.')
        return redirect('accounts:tutor_dashboard')
    
    # CHECK: If learners have already completed this assessment
    completed_count = ModuleProgress.objects.filter(
        module=module,
        is_completed=True
    ).count()
    
    if completed_count > 0 and request.method == 'GET':
        messages.warning(
            request,
            f'⚠️ Warning: {completed_count} learner(s) have already completed this assessment. '
            f'After adding questions, you should reset the assessment so they can retake it with the new questions.'
        )
    
    if request.method == 'POST':
        form = QuestionForm(request.POST)
        formset = ChoiceFormSet(request.POST)
        
        if form.is_valid() and formset.is_valid():
            question = form.save(commit=False)
            question.module = module
            question.save()
            
            choices = formset.save(commit=False)
            has_correct = False
            
            for choice in choices:
                choice.question = question
                choice.save()
                if choice.is_correct:
                    has_correct = True
            
            for obj in formset.deleted_objects:
                obj.delete()
            
            if not has_correct:
                messages.warning(request, 'Question created but no correct answer was marked.')
            else:
                messages.success(request, 'Question created successfully!')
            
            # Remind about reset if learners completed
            if completed_count > 0:
                messages.info(
                    request,
                    f'💡 Remember: {completed_count} learner(s) have completed this assessment. '
                    f'Consider resetting it so they can retake with the new question.'
                )
            
            return redirect('courses:manage_module_questions', pk=module.pk)
    else:
        next_order = module.questions.count()
        form = QuestionForm(initial={'order': next_order})
        formset = ChoiceFormSet()
    
    return render(request, 'courses/create_question.html', {
        'form': form,
        'formset': formset,
        'module': module,
        'completed_count': completed_count,  # Pass to template
    })


@login_required
@approved_tutor_required
def edit_question(request, pk):
    """Edit a question and its choices"""
    question = get_object_or_404(Question, pk=pk)
    
    if question.module.course.certification.tutor != request.user:
        messages.error(request, 'You do not have permission to edit this question.')
        return redirect('accounts:tutor_dashboard')
    
    if request.method == 'POST':
        form = QuestionForm(request.POST, instance=question)
        formset = ChoiceFormSet(request.POST, instance=question)
        
        if form.is_valid() and formset.is_valid():
            form.save()
            choices = formset.save()
            
            # Handle deleted choices
            for obj in formset.deleted_objects:
                obj.delete()
            
            # Verify at least one correct answer
            has_correct = question.choices.filter(is_correct=True).exists()
            if not has_correct:
                messages.warning(request, 'Question updated but no correct answer is marked!')
            else:
                messages.success(request, 'Question updated successfully!')
            
            return redirect('courses:manage_module_questions', pk=question.module.pk)
    else:
        form = QuestionForm(instance=question)
        formset = ChoiceFormSet(instance=question)
    
    return render(request, 'courses/edit_question.html', {
        'form': form,
        'formset': formset,
        'question': question
    })


@login_required
@approved_tutor_required
def delete_question(request, pk):
    """Delete a question"""
    question = get_object_or_404(Question, pk=pk)
    module_pk = question.module.pk
    
    if question.module.course.certification.tutor != request.user:
        messages.error(request, 'You do not have permission to delete this question.')
        return redirect('accounts:tutor_dashboard')
    
    if request.method == 'POST':
        question.delete()
        messages.success(request, 'Question deleted successfully!')
        return redirect('courses:manage_module_questions', pk=module_pk)
    
    return render(request, 'courses/delete_question.html', {'question': question})


# =============================================================================
# LEARNER VIEWS - Course Browsing and Enrollment
# =============================================================================

def certification_list(request):
    """List all available certifications"""
    certifications = ProfessionalCertification.objects.filter(
        is_published=True
    ).annotate(
        total_courses=Count('courses'),
        enrolled_count=Count('enrollments', filter=Q(enrollments__is_active=True))
    ).select_related('tutor')
    
    # Filter enrolled if user is authenticated learner
    if request.user.is_authenticated and request.user.user_type == 'learner':
        enrolled_ids = Enrollment.objects.filter(
            learner=request.user,
            is_active=True
        ).values_list('certification_id', flat=True)
        
        for cert in certifications:
            cert.is_enrolled = cert.id in enrolled_ids
    
    context = {
        'certifications': certifications,
    }
    
    return render(request, 'courses/certification_list.html', context)


def certification_detail(request, pk):
    """View certification details"""
    certification = get_object_or_404(
        ProfessionalCertification.objects.select_related('tutor'),
        pk=pk,
        is_published=True
    )
    
    courses = certification.courses.all().prefetch_related('modules')
    
    # Check if user is enrolled
    is_enrolled = False
    enrollment = None
    progress = 0
    
    if request.user.is_authenticated and request.user.user_type == 'learner':
        try:
            enrollment = Enrollment.objects.get(
                learner=request.user,
                certification=certification,
                is_active=True
            )
            is_enrolled = True
            progress = enrollment.get_progress_percentage()
        except Enrollment.DoesNotExist:
            pass
    
    context = {
        'certification': certification,
        'courses': courses,
        'is_enrolled': is_enrolled,
        'enrollment': enrollment,
        'progress': progress,
    }
    
    return render(request, 'courses/certification_detail.html', context)


@login_required
@learner_required
def enroll_certification(request, pk):
    """Enroll in a certification"""
    certification = get_object_or_404(
        ProfessionalCertification,
        pk=pk,
        is_published=True
    )
    
    # Check if already enrolled
    existing_enrollment = Enrollment.objects.filter(
        learner=request.user,
        certification=certification
    ).first()
    
    if existing_enrollment:
        if existing_enrollment.is_active:
            messages.info(request, 'You are already enrolled in this certification.')
        else:
            existing_enrollment.is_active = True
            existing_enrollment.save()
            messages.success(request, 'Re-enrolled successfully!')
        return redirect('courses:my_learning', enrollment_id=existing_enrollment.pk)
    
    # Create new enrollment
    enrollment = Enrollment.objects.create(
        learner=request.user,
        certification=certification
    )
    
    messages.success(request, f'Successfully enrolled in {certification.title}!')
    return redirect('courses:my_learning', enrollment_id=enrollment.pk)


@login_required
@learner_required
def my_learning(request, enrollment_id):
    """View enrolled certification with progress"""
    enrollment = get_object_or_404(
        Enrollment,
        pk=enrollment_id,
        learner=request.user
    )
    
    courses = enrollment.certification.courses.all().prefetch_related('modules')
    
    # Get or create course progress for each course
    course_data = []
    for course in courses:
        course_progress, created = CourseProgress.objects.get_or_create(
            enrollment=enrollment,
            course=course
        )
        
        modules = course.modules.all()
        module_data = []
        
        for module in modules:
            module_progress, created = ModuleProgress.objects.get_or_create(
                enrollment=enrollment,
                module=module
            )
            
            # For assessment modules, get attempt info
            attempts_left = None
            can_attempt = True
            next_attempt_time = None
            
            if module.is_assessment:
                attempts = AssessmentAttempt.objects.filter(
                    module_progress=module_progress
                ).order_by('-attempted_at')
                
                attempts_count = attempts.count()
                attempts_left = module.max_attempts - attempts_count
                
                if attempts_count >= module.max_attempts and not module_progress.is_completed:
                    last_attempt = attempts.first()
                    cooldown_end = last_attempt.attempted_at + timedelta(hours=module.retry_cooldown_hours)
                    
                    if timezone.now() < cooldown_end:
                        can_attempt = False
                        next_attempt_time = cooldown_end
                    else:
                        # Reset attempts after cooldown
                        attempts_left = module.max_attempts
            
            module_data.append({
                'module': module,
                'progress': module_progress,
                'attempts_left': attempts_left,
                'can_attempt': can_attempt,
                'next_attempt_time': next_attempt_time,
            })
        
        course_data.append({
            'course': course,
            'progress': course_progress,
            'modules': module_data,
            'completion_percentage': course_progress.get_completion_percentage(),
        })
    
    context = {
        'enrollment': enrollment,
        'course_data': course_data,
        'overall_progress': enrollment.get_progress_percentage(),
    }
    
    return render(request, 'courses/my_learning.html', context)


def get_embed_url(url):
    if not url:
        return None  # or "" if you prefer

    if 'youtube.com' in url:
        return url.replace('watch?v=', 'embed/')

    if 'youtu.be' in url:
        return url.replace('youtu.be/', 'www.youtube.com/embed/')

    if 'vimeo.com' in url:
        return url.replace('vimeo.com', 'player.vimeo.com/video')

    return url


@login_required
@learner_required
def view_module(request, enrollment_id, module_pk):
    """View a module's content"""
    enrollment = get_object_or_404(Enrollment, pk=enrollment_id, learner=request.user)
    module = get_object_or_404(Module, pk=module_pk)
    
    # Verify module belongs to enrolled certification
    if module.course.certification != enrollment.certification:
        messages.error(request, 'Invalid module access.')
        return redirect('courses:my_learning', enrollment_id=enrollment.pk)
    
    # Get or create module progress
    module_progress, created = ModuleProgress.objects.get_or_create(
        enrollment=enrollment,
        module=module
    )
    
    # Update last accessed
    module_progress.last_accessed = timezone.now()
    module_progress.save()
    module.embed_url = get_embed_url(module.video_url)
    
    context = {
        'enrollment': enrollment,
        'module': module,
        'module_progress': module_progress,
    }
    
    if module.is_assessment:
        # Get assessment attempts
        attempts = AssessmentAttempt.objects.filter(
            module_progress=module_progress
        ).order_by('-attempted_at')
        
        attempts_count = attempts.count()
        
        # FIXED: Calculate attempts correctly considering cooldown
        can_attempt = True
        next_attempt_time = None
        
        if module_progress.is_completed:
            # Already passed, no more attempts needed
            attempts_left = 0
            can_attempt = False
        elif attempts_count >= module.max_attempts:
            # Check if cooldown period has passed
            last_attempt = attempts.first()
            cooldown_end = last_attempt.attempted_at + timedelta(hours=module.retry_cooldown_hours)
            
            if timezone.now() < cooldown_end:
                # Still in cooldown
                attempts_left = 0
                can_attempt = False
                next_attempt_time = cooldown_end
            else:
                # Cooldown passed - RESET attempts
                # Delete old attempts or just reset the count
                attempts_left = module.max_attempts
                can_attempt = True
                # Note: We keep old attempts for history but reset the counter
                print(f"🔄 Cooldown period passed. Resetting attempts for {enrollment.learner.username}")
        else:
            # Normal case - still have attempts
            attempts_left = module.max_attempts - attempts_count
            can_attempt = True
        
        # Get questions
        questions = module.questions.all().prefetch_related('choices')
        
        context.update({
            'questions': questions,
            'attempts': attempts,
            'attempts_left': attempts_left,
            'can_attempt': can_attempt,
            'next_attempt_time': next_attempt_time,
            'attempts_count': attempts_count,  # Add this for template
        })
        
        return render(request, 'courses/view_assessment.html', context)
    else:
        return render(request, 'courses/view_module.html', context)




@login_required
@learner_required
def mark_module_completed(request, enrollment_id, module_pk):
    """Toggle module completion status"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request method'}, status=400)
    
    enrollment = get_object_or_404(Enrollment, pk=enrollment_id, learner=request.user)
    module = get_object_or_404(Module, pk=module_pk)
    
    # Cannot manually complete assessment modules
    if module.is_assessment:
        return JsonResponse({'error': 'Assessment modules cannot be manually completed'}, status=400)
    
    module_progress, created = ModuleProgress.objects.get_or_create(
        enrollment=enrollment,
        module=module
    )
    
    module_progress.is_completed = True
    module_progress.completed_at = timezone.now()
    status = 'complete'
    message = 'Module marked as complete'
    
    module_progress.save()
    
    # Check if course is now complete
    check_and_update_course_completion(enrollment, module.course)
    
    # Check if all courses are complete and issue certificate
    check_and_issue_certificate(enrollment)
    
    return JsonResponse({
        'success': True,
        'status': status,
        'message': message
    })

@login_required
@approved_tutor_required
def reset_assessment_for_all(request, module_pk):
    """
    Reset assessment for all learners when questions are added/modified
    Only available for assessment modules
    """
    module = get_object_or_404(Module, pk=module_pk, is_assessment=True)
    
    if module.course.certification.tutor != request.user:
        messages.error(request, 'You do not have permission to reset this assessment.')
        return redirect('accounts:tutor_dashboard')
    # completed_modules = module.module_progresses.filter(is_completed=True).count()
    
    if request.method == 'POST':
        # Reset all learner progress for this module
        module_progresses = ModuleProgress.objects.filter(
            module=module,
            is_completed=True
        )
        
        count = module_progresses.count()
        
        # Mark as incomplete but keep attempt history
        for progress in module_progresses:
            progress.is_completed = False
            progress.completed_at = None
            progress.save()
            
            # Also update course progress
            course_progress = CourseProgress.objects.filter(
                enrollment=progress.enrollment,
                course=module.course
            ).first()
            
            if course_progress:
                course_progress.is_completed = False
                course_progress.completed_at = None
                course_progress.save()
        
        messages.success(
            request, 
            f'Assessment reset for {count} learner(s). They can now retake with the updated questions.'
        )
        
        return redirect('courses:manage_module_questions', pk=module_pk)
    
    # Get count of affected learners
    completed_count = ModuleProgress.objects.filter(
        module=module,
        is_completed=True
    ).count()
    
    context = {
        'module': module,
        'completed_count': completed_count,
    }
    
    return render(request, 'courses/reset_assessment_confirm.html', context)

@login_required
@learner_required
def submit_assessment(request, enrollment_id, module_pk):
    """Submit assessment answers"""
    if request.method != 'POST':
        messages.error(request, 'Invalid request method.')
        return redirect('courses:my_learning', enrollment_id=enrollment_id)
    
    enrollment = get_object_or_404(Enrollment, pk=enrollment_id, learner=request.user)
    module = get_object_or_404(Module, pk=module_pk, is_assessment=True)
    
    module_progress, created = ModuleProgress.objects.get_or_create(
        enrollment=enrollment,
        module=module
    )
    
    # Check attempts
    attempts = AssessmentAttempt.objects.filter(
        module_progress=module_progress
    ).order_by('-attempted_at')
    
    attempts_count = attempts.count()
    
    if attempts_count >= module.max_attempts and not module_progress.is_completed:
        last_attempt = attempts.first()
        cooldown_end = last_attempt.attempted_at + timedelta(hours=module.retry_cooldown_hours)
        
        if timezone.now() < cooldown_end:
            messages.error(request, f'You have exhausted all attempts. Please wait until {cooldown_end.strftime("%Y-%m-%d %H:%M")} to retry.')
            return redirect('courses:view_module', enrollment_id=enrollment_id, module_pk=module_pk)
        else:
            # Cooldown has passed - effectively reset by allowing new attempt
            # We keep old attempts for history but don't count them anymore
            print(f"🔄 Cooldown passed. Allowing new attempt for {enrollment.learner.username}")
            # Reset the counter by archiving old attempts (mark them as archived)
            attempts.update(archived=False)  # You might need to add this field, or just proceed
            attempts_count = 0  # Reset count after cooldown
    
    # Get submitted answers
    answers = {}
    questions = module.questions.all()
    
    for question in questions:
        answer_key = f'question_{question.id}'
        # Get all selected choices for this question (for checkbox support)
        choice_ids = request.POST.getlist(answer_key)
        if choice_ids:
            answers[str(question.id)] = choice_ids  # Store as list
    
    # Check if all questions are answered
    if len(answers) != questions.count():
        messages.error(request, 'Please answer all questions before submitting.')
        return redirect('courses:view_module', enrollment_id=enrollment_id, module_pk=module_pk)
    
    # Calculate score
    correct_answers = 0
    total_questions = questions.count()
    
    for question in questions:
        submitted_choice_ids = answers.get(str(question.id), [])
        if not isinstance(submitted_choice_ids, list):
            submitted_choice_ids = [submitted_choice_ids]
        
        correct_choices = set(
            str(cid) for cid in
            question.choices.filter(is_correct=True)
            .values_list('id', flat=True)
        )

        # Submitted choices (already strings)
        submitted_choices = set(submitted_choice_ids)
        
        # Check if submitted choices match correct choices exactly
        if submitted_choices == correct_choices:
            correct_answers += 1
    
    score = (correct_answers / total_questions) * 100 if total_questions > 0 else 0
    passed = score >= module.pass_percentage
    
    # Create assessment attempt
    attempt = AssessmentAttempt.objects.create(
        module_progress=module_progress,
        score=score,
        passed=passed,
        answers=answers
    )
    
    # FIXED: Count only non-archived attempts (if you add archived field)
    # Or count attempts after the last cooldown reset
    current_attempts = AssessmentAttempt.objects.filter(
        module_progress=module_progress
    ).count()
    
    # Update module progress if passed
    if passed:
        module_progress.is_completed = True
        module_progress.completed_at = timezone.now()
        module_progress.save()
        
        messages.success(request, f'🎉 Congratulations! You passed with a score of {score:.1f}%')
        
        # Check course completion
        check_and_update_course_completion(enrollment, module.course)
        
        # Check certification completion and issue certificate
        certification_completed = check_and_issue_certificate(enrollment)
        
        if certification_completed:
            messages.success(request, '🏆 Amazing! You have completed the entire certification. Check your email for the certificate!')
    else:
        # Calculate remaining attempts correctly
        attempts_left = module.max_attempts - current_attempts
        
        if attempts_left > 0:
            messages.warning(
                request, 
                f'You scored {score:.1f}%. You need {module.pass_percentage}% to pass. '
                f'You have {attempts_left} attempt(s) remaining.'
            )
        else:
            messages.error(
                request, 
                f'You scored {score:.1f}%. You have used all {module.max_attempts} attempts. '
                f'You can retry after {module.retry_cooldown_hours} hours.'
            )
    
    return redirect('courses:view_module', enrollment_id=enrollment_id, module_pk=module_pk)


def check_and_update_course_completion(enrollment, course):
    """Check if all modules in a course are complete and update course progress"""
    course_progress, created = CourseProgress.objects.get_or_create(
        enrollment=enrollment,
        course=course
    )
    
    # Get all modules in the course
    modules = course.modules.all()
    total_modules = modules.count()
    
    if total_modules == 0:
        return False
    
    # Count completed modules
    completed_count = 0
    for module in modules:
        module_progress = ModuleProgress.objects.filter(
            enrollment=enrollment,
            module=module,
            is_completed=True
        ).first()
        
        if module_progress:
            completed_count += 1
    
    # Check if all modules are completed
    if completed_count == total_modules:
        if not course_progress.is_completed:
            course_progress.is_completed = True
            course_progress.completed_at = timezone.now()
            course_progress.save()
            print(f"✅ Course {course.title} marked as completed!")
            return True
    else:
        # If not all complete, ensure course is not marked as completed
        if course_progress.is_completed:
            course_progress.is_completed = False
            course_progress.completed_at = None
            course_progress.save()
    
    return False


def check_and_issue_certificate(enrollment):
    """Check if all courses are complete and issue certificate"""
    
    # Check if certificate already exists
    if hasattr(enrollment, 'certificate'):
        print(f"Certificate already exists for {enrollment.learner.username}")
        return False
    
    # Get all courses in certification
    courses = enrollment.certification.courses.all()
    total_courses = courses.count()
    
    if total_courses == 0:
        print("No courses in certification")
        return False
    
    # Check if all courses are completed
    completed_courses = 0
    for course in courses:
        course_progress = CourseProgress.objects.filter(
            enrollment=enrollment,
            course=course,
            is_completed=True
        ).first()
        
        if course_progress:
            completed_courses += 1
            print(f"✅ Course {course.title} is completed")
        else:
            print(f"❌ Course {course.title} is NOT completed")
    
    print(f"Completed {completed_courses}/{total_courses} courses")
    
    # If all courses completed, generate certificate
    if completed_courses == total_courses:
        try:
            print(f"🎓 Generating certificate for {enrollment.learner.username}...")
            
            # Generate certificate
            certificate = generate_certificate(enrollment)
            
            # Mark enrollment as completed
            enrollment.completed_at = timezone.now()
            enrollment.certificate_issued = True
            enrollment.save()
            
            print(f"✅ Certificate generated: {certificate.certificate_number}")
            
            # Send certificate via email
            email_sent = send_certificate_email(enrollment, certificate)
            
            if email_sent:
                print(f"📧 Certificate email sent to {enrollment.learner.email}")
            else:
                print(f"⚠️ Failed to send certificate email")
            
            return True
        except Exception as e:
            print(f"❌ Error generating certificate: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    return False


@login_required
@learner_required
def achievements(request):
    """View learner's achievements and certificates"""
    certificates = Certificate.objects.filter(
        enrollment__learner=request.user
    ).select_related('enrollment__certification')
    
    context = {
        'certificates': certificates,
    }
    
    return render(request, 'courses/achievements.html', context)


@login_required
@learner_required
def view_certificate(request, certificate_id):
    """View a specific certificate"""
    certificate = get_object_or_404(
        Certificate,
        pk=certificate_id,
        enrollment__learner=request.user
    )
    
    context = {
        'certificate': certificate,
        'enrollment': certificate.enrollment,
    }
    
    return render(request, 'courses/view_certificate.html', context)