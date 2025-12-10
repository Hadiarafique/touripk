from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Destination, Product, CostComponent
from .utils.weather import get_weather_data
import logging

logger = logging.getLogger(__name__)

def home(request):
    featured_destinations = Destination.objects.filter(is_featured=True, is_active=True)[:6]
    return render(request, 'content/home.html', {'featured_destinations': featured_destinations})

def destination_list(request):
    destinations = Destination.objects.filter(is_active=True).order_by('-is_featured', 'name')
    return render(request, 'content/destination_list.html', {'destinations': destinations})

@login_required
def destination_detail(request, pk):
    destination = get_object_or_404(Destination, pk=pk, is_active=True)
    return render(request, 'content/destination_detail.html', {'destination': destination})

@login_required
def product_list(request):
    products = Product.objects.all()
    return render(request, 'content/product_list.html', {'products': products})

@login_required
def cost_calculator(request):
    from datetime import date
    destinations = Destination.objects.filter(is_active=True).order_by('name')
    return render(request, 'content/cost_calculator.html', {
        'destinations': destinations,
        'today': date.today().isoformat()
    })

def get_destination_costs(request):
    try:
        destination_id = request.GET.get('destination_id')
        if destination_id:
            cost_components = CostComponent.objects.filter(destination_id=destination_id)
            data = [{
                'id': comp.id,
                'name': comp.name,
                'category': comp.category,
                'base_cost': float(comp.base_cost),
                'unit': comp.unit,
                'description': comp.description
            } for comp in cost_components]
            return JsonResponse({'costs': data})
        return JsonResponse({'costs': []})
    except Exception as e:
        logger.error(f"Error fetching destination costs: {str(e)}")
        return JsonResponse({'error': 'Failed to fetch costs'}, status=500)

@login_required
def check_weather(request):
    weather_data = None
    city = request.GET.get('city')
    
    if city:
        try:
            weather_data = get_weather_data(city)
        except Exception as e:
            logger.error(f"Error fetching weather data: {str(e)}")
            weather_data = None
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'weather_data': weather_data})
    
    return render(request, 'content/check_weather.html', {
        'weather_data': weather_data,
        'city': city
    })
