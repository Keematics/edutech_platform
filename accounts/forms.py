"""
Forms for user authentication and profile management
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.exceptions import ValidationError
from datetime import date
from .models import User, LearnerProfile, TutorProfile


class UserLoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username',
            'required': 'required'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password',
            'required': 'required'
        })
    )


class LearnerRegistrationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'})
    )
    date_of_birth = forms.DateField(
        required=True,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    city = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'})
    )
    state = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'State'})
    )
    country = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Country'})
    )
    matric_number = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Matric Number (Optional)'})
    )
    reason_for_learning = forms.ChoiceField(
        choices=LearnerProfile.REASON_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    current_education_level = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Current Education Level'})
    )
    institution = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Institution'})
    )
    learning_goals = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Your learning goals'})
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm Password'})

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError('This email is already registered.')
        return email

    def clean_date_of_birth(self):
        dob = self.cleaned_data.get('date_of_birth')
        if dob:
            today = date.today()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            if age < 13:
                raise ValidationError('You must be at least 13 years old to register.')
            if age > 120:
                raise ValidationError('Please enter a valid date of birth.')
        return dob

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.user_type = 'learner'
        user.date_of_birth = self.cleaned_data['date_of_birth']
        user.city = self.cleaned_data['city']
        user.state = self.cleaned_data['state']
        user.country = self.cleaned_data['country']
        user.matric_number = self.cleaned_data.get('matric_number')
        
        if commit:
            user.save()
            LearnerProfile.objects.create(
                user=user,
                reason_for_learning=self.cleaned_data['reason_for_learning'],
                current_education_level=self.cleaned_data.get('current_education_level', ''),
                institution=self.cleaned_data.get('institution', ''),
                learning_goals=self.cleaned_data.get('learning_goals', '')
            )
        return user


class TutorRegistrationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'})
    )
    phone_number = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone Number'})
    )
    city = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'})
    )
    state = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'State'})
    )
    country = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Country'})
    )
    employment_status = forms.ChoiceField(
        choices=TutorProfile.EMPLOYMENT_STATUS_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    current_company = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Current Company'})
    )
    previous_company = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Previous Company'})
    )
    years_of_experience = forms.IntegerField(
        required=True,
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Years of Experience'})
    )
    highest_education = forms.ChoiceField(
        choices=TutorProfile.EDUCATION_LEVEL_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    specialization = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Specialization (e.g., Network Security)'})
    )
    certifications = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'List your certifications'})
    )
    linkedin_url = forms.URLField(
        required=False,
        widget=forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'LinkedIn Profile URL'})
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm Password'})

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError('This email is already registered.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.user_type = 'tutor'
        user.phone_number = self.cleaned_data['phone_number']
        user.city = self.cleaned_data['city']
        user.state = self.cleaned_data['state']
        user.country = self.cleaned_data['country']
        
        if commit:
            user.save()
            TutorProfile.objects.create(
                user=user,
                employment_status=self.cleaned_data['employment_status'],
                current_company=self.cleaned_data.get('current_company', ''),
                previous_company=self.cleaned_data.get('previous_company', ''),
                years_of_experience=self.cleaned_data['years_of_experience'],
                highest_education=self.cleaned_data['highest_education'],
                specialization=self.cleaned_data['specialization'],
                certifications=self.cleaned_data.get('certifications', ''),
                linkedin_url=self.cleaned_data.get('linkedin_url', '')
            )
        return user


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone_number', 'profile_picture', 
                  'city', 'state', 'country', 'bio']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'profile_picture': forms.FileInput(attrs={'class': 'form-control'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'state': forms.TextInput(attrs={'class': 'form-control'}),
            'country': forms.TextInput(attrs={'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }


class LearnerProfileForm(forms.ModelForm):
    class Meta:
        model = LearnerProfile
        fields = ['reason_for_learning', 'current_education_level', 'institution', 
                  'preferred_learning_time', 'learning_goals', 'signature']
        widgets = {
            'reason_for_learning': forms.Select(attrs={'class': 'form-control'}),
            'current_education_level': forms.TextInput(attrs={'class': 'form-control'}),
            'institution': forms.TextInput(attrs={'class': 'form-control'}),
            'preferred_learning_time': forms.TextInput(attrs={'class': 'form-control'}),
            'learning_goals': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'signature': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/png,image/jpeg,image/jpg'
            }),
        }
        help_texts = {
            'signature': 'Upload a transparent PNG of your signature for certificates (optional)'
        }


class TutorProfileForm(forms.ModelForm):
    class Meta:
        model = TutorProfile
        fields = ['employment_status', 'current_company', 'previous_company', 
                  'years_of_experience', 'highest_education', 'specialization', 
                  'certifications', 'linkedin_url', 'portfolio_url']
        widgets = {
            'employment_status': forms.Select(attrs={'class': 'form-control'}),
            'current_company': forms.TextInput(attrs={'class': 'form-control'}),
            'previous_company': forms.TextInput(attrs={'class': 'form-control'}),
            'years_of_experience': forms.NumberInput(attrs={'class': 'form-control'}),
            'highest_education': forms.Select(attrs={'class': 'form-control'}),
            'specialization': forms.TextInput(attrs={'class': 'form-control'}),
            'certifications': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'linkedin_url': forms.URLInput(attrs={'class': 'form-control'}),
            'portfolio_url': forms.URLInput(attrs={'class': 'form-control'}),
            'signature': forms.FileInput(attrs={
                    'class': 'form-control',
                    'accept': 'image/png,image/jpeg,image/jpg'
                }),
            }
        help_texts = {
            'signature': 'Upload a transparent PNG of your signature for certificates (optional)'
        }