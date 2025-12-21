"""
User models for accounts app
"""
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from cloudinary.models import CloudinaryField

class User(AbstractUser):
    USER_TYPE_CHOICES = (
        ('learner', 'Learner'),
        ('tutor', 'Tutor'),
    )
    
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    profile_picture = CloudinaryField('profile_picture', null=True, blank=True)
    date_of_birth = models.DateField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    matric_number = models.CharField(max_length=50, blank=True, null=True, unique=True)
    bio = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email', 'user_type']
    
    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"
    
    class Meta:
        ordering = ['-created_at']


class LearnerProfile(models.Model):
    REASON_CHOICES = (
        ('career_switch', 'Career Switch'),
        ('skill_upgrade', 'Skill Upgrade'),
        ('academic', 'Academic Purpose'),
        ('personal_interest', 'Personal Interest'),
        ('certification', 'Professional Certification'),
    )
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='learner_profile')
    reason_for_learning = models.CharField(max_length=50, choices=REASON_CHOICES)
    current_education_level = models.CharField(max_length=100, blank=True)
    institution = models.CharField(max_length=200, blank=True)
    preferred_learning_time = models.CharField(max_length=50, blank=True)
    learning_goals = models.TextField(blank=True)
    
    # ADD THIS FIELD - Signature for certificate
    signature = CloudinaryField('signatures', null=True, blank=True,
                               help_text="Upload your signature (transparent PNG preferred)")
    
    def __str__(self):
        return f"Learner: {self.user.username}"


class TutorProfile(models.Model):
    EMPLOYMENT_STATUS_CHOICES = (
        ('employed', 'Employed'),
        ('self_employed', 'Self Employed'),
        ('unemployed', 'Unemployed'),
        ('student', 'Student'),
    )
    
    EDUCATION_LEVEL_CHOICES = (
        ('high_school', 'High School'),
        ('associate', 'Associate Degree'),
        ('bachelor', 'Bachelor Degree'),
        ('master', 'Master Degree'),
        ('phd', 'PhD'),
        ('professional', 'Professional Certification'),
    )
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='tutor_profile')
    employment_status = models.CharField(max_length=20, choices=EMPLOYMENT_STATUS_CHOICES)
    current_company = models.CharField(max_length=200, blank=True)
    previous_company = models.CharField(max_length=200, blank=True)
    years_of_experience = models.PositiveIntegerField(default=0)
    highest_education = models.CharField(max_length=20, choices=EDUCATION_LEVEL_CHOICES)
    specialization = models.CharField(max_length=200)
    certifications = models.TextField(blank=True, help_text="List your certifications")
    linkedin_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)
    is_approved = models.BooleanField(default=False)
    approval_date = models.DateTimeField(blank=True, null=True)
    rejection_reason = models.TextField(blank=True)
    
    signature = CloudinaryField('signatures', null=True, blank=True,
                               help_text="Upload your signature (transparent PNG preferred)")
    
    def __str__(self):
        return f"Tutor: {self.user.username} - {'Approved' if self.is_approved else 'Pending'}"
    
    class Meta:
        ordering = ['-user__created_at']
