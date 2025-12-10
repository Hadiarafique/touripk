from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.exceptions import ValidationError
from .models import CustomUser
import re


class UserRegistrationForm(UserCreationForm):
    """Secure user registration form with validation - Email and Password only"""
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address',
            'autocomplete': 'email',
            'autofocus': True
        }),
        help_text='We will send password reset links to this email'
    )
    
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Create a strong password',
            'autocomplete': 'new-password'
        }),
        help_text='Must be at least 8 characters with letters and numbers'
    )
    
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Re-enter your password',
            'autocomplete': 'new-password'
        }),
        help_text='Enter the same password again for verification'
    )

    class Meta:
        model = CustomUser
        fields = ['email', 'password1', 'password2']

    def clean_email(self):
        """Validate email is unique and properly formatted"""
        email = self.cleaned_data.get('email', '').lower().strip()
        
        if not email:
            raise ValidationError('Email is required')
        
        # Check if email already exists
        if CustomUser.objects.filter(email=email).exists():
            raise ValidationError('This email address is already registered. Please login or use a different email.')
        
        # Validate email domain (basic check for common typos)
        domain = email.split('@')[-1]
        if domain.count('.') == 0:
            raise ValidationError('Please enter a valid email address with a proper domain')
        
        return email

    def clean_password1(self):
        """Additional password validation"""
        password = self.cleaned_data.get('password1')
        
        if not password:
            raise ValidationError('Password is required')
        
        # Minimum length
        if len(password) < 8:
            raise ValidationError('Password must be at least 8 characters long')
        
        # Check for at least one letter and one number
        if not re.search(r'[a-zA-Z]', password):
            raise ValidationError('Password must contain at least one letter')
        
        if not re.search(r'\d', password):
            raise ValidationError('Password must contain at least one number')
        
        # Check for common weak passwords
        common_passwords = ['12345678', 'password', 'password123', 'qwerty123', 'abc12345']
        if password.lower() in common_passwords:
            raise ValidationError('This password is too common. Please choose a stronger password.')
        
        return password

    def clean(self):
        """Cross-field validation"""
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        email = cleaned_data.get('email')
        
        # Check passwords match
        if password1 and password2 and password1 != password2:
            raise ValidationError('The two password fields must match')
        
        # Check password doesn't contain email
        if password1 and email:
            email_part = email.split('@')[0].lower()
            if email_part in password1.lower():
                self.add_error('password1', 'Password should not contain your email address')
        
        return cleaned_data


class UserLoginForm(AuthenticationForm):
    """Secure login form with proper validation"""
    
    username = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address',
            'autocomplete': 'email',
            'autofocus': True
        })
    )
    
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your password',
            'autocomplete': 'current-password'
        })
    )
    
    remember_me = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label='Remember me for 30 days'
    )
    
    error_messages = {
        'invalid_login': 'Invalid email or password. Please try again.',
        'inactive': 'This account has been disabled. Please contact support.',
    }

    def clean(self):
        """Additional login validation"""
        cleaned_data = super().clean()
        
        # Add rate limiting check (basic implementation)
        # In production, use django-ratelimit or similar
        username = cleaned_data.get('username')
        
        if username:
            # Convert email to lowercase for consistency
            cleaned_data['username'] = username.lower()
        
        return cleaned_data
