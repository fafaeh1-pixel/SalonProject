from django.urls import path
from . import views
app_name = 'reports'
urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('appointments/', views.all_appointments, name='appointments'),
    path('stylists/', views.manage_stylists, name='stylists'),
    path('inventory/', views.manage_inventory, name='inventory'),
]
