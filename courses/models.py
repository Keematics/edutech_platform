"""
Course models for the learning platform
"""
from django.db import models
from cloudinary.models import CloudinaryField
from django.core.validators import MinValueValidator, MaxValueValidator
from accounts.models import User
import uuid


class ProfessionalCertification(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField()
    tutor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='certifications')
    thumbnail = CloudinaryField('certification', null=True, blank=True)
    duration_weeks = models.PositiveIntegerField(help_text="Estimated completion time in weeks")
    difficulty_level = models.CharField(
        max_length=20,
        choices=[
            ('beginner', 'Beginner'),
            ('intermediate', 'Intermediate'),
            ('advanced', 'Advanced')
        ],
        default='beginner'
    )
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title
    
    def get_total_courses(self):
        return self.courses.count()
    
    def get_enrolled_count(self):
        return self.enrollments.filter(is_active=True).count()
    
    class Meta:
        ordering = ['-created_at']


class Course(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    certification = models.ForeignKey(
        ProfessionalCertification, 
        on_delete=models.CASCADE, 
        related_name='courses'
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.certification.title} - {self.title}"
    
    def get_modules_count(self):
        return self.modules.count()
    
    class Meta:
        ordering = ['order', 'created_at']
        unique_together = ['certification', 'order']


class Module(models.Model):
    MODULE_TYPE_CHOICES = [
        ('video', 'Video'),
        ('text', 'Text'),
        ('image', 'Image'),
        ('mixed', 'Mixed Content'),
        ('assessment', 'Assessment'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200)
    module_type = models.CharField(max_length=20, choices=MODULE_TYPE_CHOICES)
    order = models.PositiveIntegerField(default=0)
    
    # Content fields
    video_url = models.URLField(blank=True, null=True, help_text="YouTube or Vimeo URL")
    text_content = models.TextField(blank=True, help_text="Rich text content with formatting")
    image = CloudinaryField('module_images', null=True, blank=True)
    
    # Assessment specific fields
    is_assessment = models.BooleanField(default=False)
    pass_percentage = models.IntegerField(
        default=80,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    max_attempts = models.PositiveIntegerField(default=3)
    retry_cooldown_hours = models.PositiveIntegerField(
        default=24,
        help_text="Hours to wait before retry after max attempts"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.course.title} - {self.title}"
    
    def is_last_module_in_course(self):
        return self.order == self.course.modules.count()
    
    class Meta:
        ordering = ['order', 'created_at']
        unique_together = ['course', 'order']


class Question(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    module = models.ForeignKey(
        Module, 
        on_delete=models.CASCADE, 
        related_name='questions',
        limit_choices_to={'is_assessment': True}
    )
    question_text = models.TextField()
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Q{self.order}: {self.question_text[:50]}"
    
    class Meta:
        ordering = ['order', 'created_at']


class Choice(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    choice_text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return f"{self.choice_text[:50]} - {'Correct' if self.is_correct else 'Wrong'}"
    
    class Meta:
        ordering = ['order']


class Enrollment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    learner = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='enrollments',
        limit_choices_to={'user_type': 'learner'}
    )
    certification = models.ForeignKey(
        ProfessionalCertification, 
        on_delete=models.CASCADE, 
        related_name='enrollments'
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    certificate_issued = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.learner.username} - {self.certification.title}"
    
    def get_progress_percentage(self):
        total_modules = Module.objects.filter(
            course__certification=self.certification
        ).count()
        
        if total_modules == 0:
            return 0
        
        completed_modules = ModuleProgress.objects.filter(
            enrollment=self,
            is_completed=True
        ).count()
        
        return int((completed_modules / total_modules) * 100)
    
    def is_completed(self):
        total_courses = self.certification.courses.count()
        completed_courses = CourseProgress.objects.filter(
            enrollment=self,
            is_completed=True
        ).count()
        return total_courses > 0 and total_courses == completed_courses
    
    class Meta:
        unique_together = ['learner', 'certification']
        ordering = ['-enrolled_at']


class CourseProgress(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='course_progress')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.enrollment.learner.username} - {self.course.title}"
    
    def get_completion_percentage(self):
        total_modules = self.course.modules.count()
        if total_modules == 0:
            return 0
        
        completed_modules = ModuleProgress.objects.filter(
            enrollment=self.enrollment,
            module__course=self.course,
            is_completed=True
        ).count()
        
        return int((completed_modules / total_modules) * 100)
    
    class Meta:
        unique_together = ['enrollment', 'course']
        ordering = ['course__order']


class ModuleProgress(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='module_progress')
    module = models.ForeignKey(Module, on_delete=models.CASCADE)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(blank=True, null=True)
    last_accessed = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.enrollment.learner.username} - {self.module.title}"
    
    class Meta:
        unique_together = ['enrollment', 'module']
        ordering = ['module__order']


class AssessmentAttempt(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    module_progress = models.ForeignKey(
        ModuleProgress, 
        on_delete=models.CASCADE, 
        related_name='attempts'
    )
    score = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    passed = models.BooleanField(default=False)
    attempted_at = models.DateTimeField(auto_now_add=True)
    answers = models.JSONField(default=dict)  # Store question_id: choice_id mappings
    
    def __str__(self):
        return f"Attempt {self.id} - Score: {self.score}%"
    
    class Meta:
        ordering = ['-attempted_at']


class Certificate(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    enrollment = models.OneToOneField(Enrollment, on_delete=models.CASCADE, related_name='certificate')
    certificate_number = models.CharField(max_length=50, unique=True)
    issued_at = models.DateTimeField(auto_now_add=True)
    certificate_file = CloudinaryField('certificate_files', null=True, blank=True)
    
    def __str__(self):
        return f"Certificate {self.certificate_number} - {self.enrollment.learner.username}"
    
    def save(self, *args, **kwargs):
        if not self.certificate_number:
            # Generate unique certificate number
            import random
            import string
            timestamp = self.issued_at.strftime('%Y%m%d') if self.issued_at else ''
            random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
            self.certificate_number = f"CERT-{timestamp}-{random_str}"
        super().save(*args, **kwargs)
    
    class Meta:
        ordering = ['-issued_at']