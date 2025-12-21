"""
Forms for course management
"""
from django import forms
from django.core.exceptions import ValidationError
import bleach
from .models import (
    ProfessionalCertification, Course, Module, 
    Question, Choice
)


class ProfessionalCertificationForm(forms.ModelForm):
    class Meta:
        model = ProfessionalCertification
        fields = ['title', 'description', 'thumbnail', 'duration_weeks', 
                  'difficulty_level', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Network Administrator Professional Certificate'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Describe what learners will gain from this certification...'
            }),
            'thumbnail': forms.FileInput(attrs={'class': 'form-control'}),
            'duration_weeks': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'placeholder': 'Estimated weeks to complete'
            }),
            'difficulty_level': forms.Select(attrs={'class': 'form-control'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_title(self):
        title = self.cleaned_data.get('title')
        if len(title) < 10:
            raise ValidationError('Title must be at least 10 characters long.')
        return title

    def clean_duration_weeks(self):
        duration = self.cleaned_data.get('duration_weeks')
        if duration < 1:
            raise ValidationError('Duration must be at least 1 week.')
        if duration > 104:  # 2 years
            raise ValidationError('Duration cannot exceed 104 weeks.')
        return duration


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['title', 'description', 'order']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Introduction to Networking Fundamentals'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe the course content and objectives...'
            }),
            'order': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'placeholder': 'Order in the certification (0, 1, 2...)'
            }),
        }

    def clean_title(self):
        title = self.cleaned_data.get('title')
        if len(title) < 5:
            raise ValidationError('Course title must be at least 5 characters long.')
        return title


class ModuleForm(forms.ModelForm):
    class Meta:
        model = Module
        fields = ['title', 'module_type', 'order', 'video_url', 'text_content', 
                  'image', 'is_assessment', 'pass_percentage', 'max_attempts', 
                  'retry_cooldown_hours']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Understanding OSI Model'
            }),
            'module_type': forms.Select(attrs={
                'class': 'form-control',
                'id': 'module_type_select'
            }),
            'order': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),
            'video_url': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://youtube.com/watch?v=...'
            }),
            'text_content': forms.Textarea(attrs={
                'class': 'form-control rich-text-editor',
                'rows': 10,
                'id': 'text_content_editor'
            }),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'is_assessment': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'id': 'is_assessment_check'
            }),
            'pass_percentage': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'max': '100',
                'value': '80'
            }),
            'max_attempts': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'value': '3'
            }),
            'retry_cooldown_hours': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'value': '24'
            }),
        }

    def clean_text_content(self):
        text_content = self.cleaned_data.get('text_content')
        if text_content:
            # Allow specific HTML tags for formatting
            allowed_tags = ['p', 'br', 'strong', 'b', 'em', 'i', 'u', 'a', 
                            'ul', 'ol', 'li', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6']
            allowed_attrs = {'a': ['href', 'title', 'target']}
            text_content = bleach.clean(
                text_content, 
                tags=allowed_tags, 
                attributes=allowed_attrs,
                strip=True
            )
        return text_content

    def clean(self):
        cleaned_data = super().clean()
        module_type = cleaned_data.get('module_type')
        video_url = cleaned_data.get('video_url')
        text_content = cleaned_data.get('text_content')
        image = cleaned_data.get('image')
        is_assessment = cleaned_data.get('is_assessment')

        if is_assessment and module_type != 'assessment':
            cleaned_data['module_type'] = 'assessment'

        if module_type == 'video' and not video_url:
            raise ValidationError('Video URL is required for video modules.')

        if module_type == 'text' and not text_content:
            raise ValidationError('Text content is required for text modules.')

        if module_type == 'image' and not image:
            raise ValidationError('Image is required for image modules.')

        return cleaned_data


class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ['question_text', 'order']
        widgets = {
            'question_text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter your question here...'
            }),
            'order': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),
        }

    def clean_question_text(self):
        question_text = self.cleaned_data.get('question_text')
        if len(question_text) < 10:
            raise ValidationError('Question must be at least 10 characters long.')
        return question_text


class ChoiceForm(forms.ModelForm):
    class Meta:
        model = Choice
        fields = ['choice_text', 'is_correct', 'order']
        widgets = {
            'choice_text': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter choice text...'
            }),
            'is_correct': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'order': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),
        }

    def clean_choice_text(self):
        choice_text = self.cleaned_data.get('choice_text')
        if len(choice_text) < 1:
            raise ValidationError('Choice text cannot be empty.')
        return choice_text


# Formset for managing multiple choices for a question
from django.forms import inlineformset_factory

ChoiceFormSet = inlineformset_factory(
    Question,
    Choice,
    form=ChoiceForm,
    extra=4,  # Show 4 empty forms by default
    max_num=10,  # Allow up to 10 choices
    can_delete=True,  # Enable delete checkbox
    validate_min=True,
    min_num=2  # Require at least 2 choices
)