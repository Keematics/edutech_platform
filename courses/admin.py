from django.contrib import admin
from .models import (
    ProfessionalCertification, Course, Module, Question, 
    Choice, Enrollment, Certificate
)

admin.site.register(ProfessionalCertification)
admin.site.register(Course)
admin.site.register(Module)
admin.site.register(Question)
admin.site.register(Choice)
admin.site.register(Enrollment)
admin.site.register(Certificate)