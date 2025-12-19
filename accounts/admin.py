from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, LearnerProfile, TutorProfile

class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'user_type', 'is_staff']
    list_filter = ['user_type', 'is_staff', 'is_active']
    fieldsets = UserAdmin.fieldsets + (
        ('Custom Fields', {'fields': ('user_type', 'phone_number', 'date_of_birth', 
                                       'city', 'state', 'country', 'matric_number')}),
    )

@admin.register(TutorProfile)
class TutorProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'is_approved', 'specialization', 'years_of_experience']
    list_filter = ['is_approved', 'employment_status', 'highest_education']
    actions = ['approve_tutors', 'reject_tutors']
    
    def approve_tutors(self, request, queryset):
        from django.utils import timezone
        queryset.update(is_approved=True, approval_date=timezone.now())
    approve_tutors.short_description = "Approve selected tutors"
    
    def reject_tutors(self, request, queryset):
        queryset.update(is_approved=False)
    reject_tutors.short_description = "Reject selected tutors"

admin.site.register(User, CustomUserAdmin)
admin.site.register(LearnerProfile)