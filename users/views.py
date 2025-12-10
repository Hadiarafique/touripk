from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic.edit import CreateView, FormView
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.debug import sensitive_post_parameters
from django_ratelimit.decorators import ratelimit
from .models import CustomUser
from .forms import UserRegistrationForm, UserLoginForm
from content.models import Destination, Product
from packages.models import Booking
import logging

logger = logging.getLogger(__name__)


class UserRegisterView(CreateView):
    """Secure user registration with proper validation"""
    model = CustomUser
    form_class = UserRegistrationForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('login')

    @method_decorator(sensitive_post_parameters('password1', 'password2'))
    @method_decorator(csrf_protect)
    @method_decorator(never_cache)
    @method_decorator(ratelimit(key='ip', rate='3/h', method='POST', block=True))
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def form_valid(self, form):
        """Save user with hashed password and log the registration"""
        try:
            user = form.save(commit=False)
            user.email = user.email.lower()  # Normalize email
            # Auto-generate username from email
            user.username = user.email.split('@')[0] + str(CustomUser.objects.count() + 1)
            user.full_name = user.email.split('@')[0]  # Use email prefix as name
            user.save()
            
            logger.info(f"New user registered: {user.email}")
            
            messages.success(
                self.request,
                'Registration successful! Please login with your email and password.'
            )
            return super().form_valid(form)
        except Exception as e:
            logger.error(f"Registration error: {str(e)}")
            messages.error(self.request, 'Registration failed. Please try again.')
            return self.form_invalid(form)

    def form_invalid(self, form):
        """Handle invalid form submission"""
        logger.warning(f"Invalid registration attempt: {form.errors}")
        messages.error(
            self.request,
            'Please correct the errors below and try again.'
        )
        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Create Your Account'
        return context


class UserLoginView(FormView):
    """Secure login view with rate limiting and session management"""
    form_class = UserLoginForm
    template_name = 'users/login.html'
    success_url = reverse_lazy('dashboard')

    @method_decorator(sensitive_post_parameters('password'))
    @method_decorator(csrf_protect)
    @method_decorator(never_cache)
    @method_decorator(ratelimit(key='ip', rate='5/5m', method='POST', block=True))
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def form_valid(self, form):
        """Authenticate and login user with session management"""
        try:
            username = form.cleaned_data['username'].lower()
            password = form.cleaned_data['password']
            remember_me = form.cleaned_data.get('remember_me', False)
            
            # Authenticate user
            user = authenticate(self.request, username=username, password=password)
            
            if user is not None:
                if user.is_active:
                    login(self.request, user)
                    
                    # Set session expiry based on remember_me
                    if remember_me:
                        self.request.session.set_expiry(2592000)  # 30 days
                    else:
                        self.request.session.set_expiry(0)  # Browser close
                    
                    logger.info(f"User logged in: {user.email}")
                    messages.success(self.request, f'Welcome back, {user.full_name}!')
                    
                    # Redirect to next page if specified
                    next_url = self.request.GET.get('next', self.success_url)
                    return redirect(next_url)
                else:
                    messages.error(self.request, 'Your account has been disabled.')
                    logger.warning(f"Disabled account login attempt: {username}")
            else:
                messages.error(self.request, 'Invalid email or password.')
                logger.warning(f"Failed login attempt for: {username}")
            
            return self.form_invalid(form)
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            messages.error(self.request, 'Login failed. Please try again.')
            return self.form_invalid(form)

    def form_invalid(self, form):
        """Handle invalid login"""
        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Login to Your Account'
        return context


@login_required
def dashboard(request):
    """User dashboard with bookings and activity"""
    try:
        destinations = Destination.objects.all()
        products = Product.objects.all()
        
        # Get user's recent bookings with related data
        recent_bookings = Booking.objects.filter(
            user=request.user
        ).select_related(
            'package', 'package__company'
        ).order_by('-created_at')[:5]
        
        # Get booking statistics
        total_bookings = Booking.objects.filter(user=request.user).count()
        confirmed_bookings = Booking.objects.filter(
            user=request.user, status='confirmed'
        ).count()
        pending_bookings = Booking.objects.filter(
            user=request.user, status='pending'
        ).count()
        
        return render(request, 'users/dashboard.html', {
            'destinations': destinations,
            'products': products,
            'recent_bookings': recent_bookings,
            'total_bookings': total_bookings,
            'confirmed_bookings': confirmed_bookings,
            'pending_bookings': pending_bookings,
        })
    except Exception as e:
        logger.error(f"Dashboard error: {str(e)}")
        messages.error(request, 'Error loading dashboard data.')
        return render(request, 'users/dashboard.html', {})
