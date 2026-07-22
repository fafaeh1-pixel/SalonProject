from django.shortcuts import render
from .models import Service, ServiceCategory

def service_list(request):
    categories = ServiceCategory.objects.filter(is_active=True).prefetch_related('services')
    return render(request, 'services/list.html', {'categories': categories})
