from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Company, Package, Booking
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


def package_list(request):
    """Display all packages grouped by company"""
    try:
        # Get filter parameters
        company_slug = request.GET.get('company')
        package_type = request.GET.get('type')
        
        # Start with active packages
        packages = Package.objects.filter(is_active=True).select_related('company')
        
        # Apply filters
        if company_slug:
            packages = packages.filter(company__slug=company_slug)
        if package_type:
            packages = packages.filter(package_type=package_type)
        
        # Get all active companies
        companies = Company.objects.filter(is_active=True)
        
        # Pagination
        paginator = Paginator(packages, 12)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context = {
            'page_obj': page_obj,
            'packages': page_obj.object_list,
            'companies': companies,
            'selected_company': company_slug,
            'selected_type': package_type,
            'package_types': Package.PACKAGE_TYPES,
        }
        
        return render(request, 'packages/package_list.html', context)
        
    except Exception as e:
        logger.error(f"Error in package_list view: {str(e)}")
        return render(request, 'packages/package_list.html', {
            'packages': [],
            'companies': [],
            'error': 'Unable to load packages at this time.'
        })


def package_detail(request, slug):
    """Display detailed package information"""
    try:
        package = get_object_or_404(Package, slug=slug, is_active=True)
        
        # Increment view count
        package.views_count += 1
        package.save(update_fields=['views_count'])
        
        # Get related packages from the same company
        related_packages = Package.objects.filter(
            company=package.company,
            is_active=True
        ).exclude(id=package.id)[:3]
        
        context = {
            'package': package,
            'related_packages': related_packages,
        }
        
        return render(request, 'packages/package_detail.html', context)
        
    except Exception as e:
        logger.error(f"Error in package_detail view: {str(e)}")
        return render(request, 'packages/package_detail.html', {
            'error': 'Package not found.'
        })


def company_detail(request, slug):
    """Display company information and their packages"""
    try:
        company = get_object_or_404(Company, slug=slug, is_active=True)
        packages = Package.objects.filter(company=company, is_active=True)
        
        # Pagination
        paginator = Paginator(packages, 9)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context = {
            'company': company,
            'page_obj': page_obj,
            'packages': page_obj.object_list,
        }
        
        return render(request, 'packages/company_detail.html', context)
        
    except Exception as e:
        logger.error(f"Error in company_detail view: {str(e)}")
        return render(request, 'packages/company_detail.html', {
            'error': 'Company not found.'
        })


@login_required
def create_booking(request, package_id):
    """Handle booking creation"""
    if request.method == 'POST':
        try:
            package = get_object_or_404(Package, id=package_id, is_active=True)
            
            # Extract form data
            travel_date_str = request.POST.get('travel_date')
            num_adults = int(request.POST.get('num_adults', 1))
            num_children = int(request.POST.get('num_children', 0))
            phone = request.POST.get('phone')
            special_requests = request.POST.get('special_requests', '')
            
            # Validate travel date
            travel_date = datetime.strptime(travel_date_str, '%Y-%m-%d').date()
            
            # Calculate total amount
            adult_price = package.price_per_person * num_adults
            child_price = (package.child_price or package.price_per_person) * num_children
            total_amount = adult_price + child_price
            
            # Create booking in database
            booking = Booking.objects.create(
                user=request.user,
                package=package,
                travel_date=travel_date,
                num_adults=num_adults,
                num_children=num_children,
                phone=phone,
                special_requests=special_requests,
                total_amount=total_amount,
                status='pending'
            )
            
            # Store booking ID in session for payment page
            request.session['pending_booking_id'] = booking.id
            
            # Redirect to payment page
            return redirect('packages:payment_page', booking_id=booking.id)
            
        except Exception as e:
            logger.error(f"Error creating booking: {str(e)}")
            messages.error(request, 'Unable to process your booking. Please try again or contact support.')
            return redirect('packages:package_detail', slug=package.slug)
    
    return redirect('packages:package_list')


def booking_confirmation(request):
    """Display booking confirmation"""
    booking_id = request.session.get('last_booking_id')
    
    if not booking_id:
        messages.warning(request, 'No booking information found.')
        return redirect('packages:package_list')
    
    try:
        booking = get_object_or_404(Booking, id=booking_id, user=request.user)
        context = {'booking': booking}
        return render(request, 'packages/booking_confirmation.html', context)
    except:
        messages.error(request, 'Unable to retrieve booking information.')
        return redirect('packages:package_list')


@login_required
def payment_page(request, booking_id):
    """Display payment page for booking"""
    try:
        booking = get_object_or_404(Booking, id=booking_id, user=request.user)
        
        # Check if already paid
        if booking.status == 'confirmed':
            request.session['last_booking_id'] = booking.id
            messages.info(request, 'This booking has already been paid.')
            return redirect('packages:booking_confirmation')
        
        context = {'booking': booking}
        return render(request, 'packages/payment_page.html', context)
    except:
        messages.error(request, 'Booking not found.')
        return redirect('packages:package_list')


@login_required
def process_payment(request, booking_id):
    """Process demo JazzCash payment"""
    if request.method == 'POST':
        try:
            booking = get_object_or_404(Booking, id=booking_id, user=request.user)
            
            # Get payment details
            payment_method = request.POST.get('payment_method')
            phone_number = request.POST.get('jazzcash_phone')
            transaction_id = request.POST.get('transaction_id', 'DEMO-' + booking.booking_reference)
            
            # Demo payment - automatically approve
            booking.status = 'confirmed'
            booking.save()
            
            # Store booking ID for confirmation
            request.session['last_booking_id'] = booking.id
            
            messages.success(
                request,
                f'Payment successful! Your booking is confirmed. Booking Reference: {booking.booking_reference}'
            )
            
            return redirect('packages:booking_confirmation')
            
        except Exception as e:
            logger.error(f"Error processing payment: {str(e)}")
            messages.error(request, 'Payment processing failed. Please try again.')
            return redirect('packages:payment_page', booking_id=booking_id)
    
    return redirect('packages:package_list')
