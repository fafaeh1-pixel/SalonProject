from django.urls import path
from . import views

app_name = 'appointments'

urlpatterns = [
    path('book/', views.book_appointment, name='book'),
    path('confirm/', views.confirm_booking, name='confirm'),
    path('payment/', views.payment_gateway, name='payment'),
    path('payment/callback/', views.payment_callback, name='payment_callback'),
    path('my/', views.my_appointments, name='my_appointments'),
    path('cancel/<int:pk>/', views.cancel_appointment, name='cancel'),
    path('stylist/calendar/', views.stylist_calendar, name='stylist_calendar'),
    path('stylist/update/<int:pk>/', views.update_appointment_status, name='update_status'),
    path('api/services/<int:category_id>/', views.get_services_by_category, name='api_services'),
    path('api/slots/', views.get_available_times, name='api_slots'),
]
