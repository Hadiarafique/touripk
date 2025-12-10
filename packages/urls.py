from django.urls import path
from . import views

app_name = 'packages'

urlpatterns = [
    path('', views.package_list, name='package_list'),
    path('package/<slug:slug>/', views.package_detail, name='package_detail'),
    path('company/<slug:slug>/', views.company_detail, name='company_detail'),
    path('booking/create/<int:package_id>/', views.create_booking, name='create_booking'),
    path('booking/payment/<int:booking_id>/', views.payment_page, name='payment_page'),
    path('booking/process-payment/<int:booking_id>/', views.process_payment, name='process_payment'),
    path('booking/confirmation/', views.booking_confirmation, name='booking_confirmation'),
]
