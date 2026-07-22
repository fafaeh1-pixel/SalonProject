from django.shortcuts import render, get_object_or_404
from .models import Stylist

def stylist_list(request):
    stylists = Stylist.objects.filter(is_available=True).select_related('user')
    specialty = request.GET.get('specialty', '')
    if specialty:
        stylists = stylists.filter(specialties__name__icontains=specialty)
    return render(request, 'stylists/list.html', {'stylists': stylists})

def stylist_detail(request, pk):
    stylist = get_object_or_404(Stylist, pk=pk)
    reviews = stylist.reviews.filter(is_approved=True).select_related('customer')
    return render(request, 'stylists/detail.html', {'stylist': stylist, 'reviews': reviews})
