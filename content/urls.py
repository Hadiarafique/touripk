from django.urls import path
from . import views

app_name = 'content'

urlpatterns = [
    path('destinations/', views.destination_list, name='destination_list'),
    path('destinations/<int:pk>/', views.destination_detail, name='destination_detail'),
    path('products/', views.product_list, name='product_list'),
    path('calculator/', views.cost_calculator, name='cost_calculator'),
    path('api/destination-costs/', views.get_destination_costs, name='get_destination_costs'),
    path('check-weather/', views.check_weather, name='check_weather'),
]