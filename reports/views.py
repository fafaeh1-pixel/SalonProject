from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Avg
from django.db.models.functions import TruncMonth, TruncDay
from django.utils import timezone
from datetime import date, timedelta
from appointments.models import Appointment
from accounts.models import User
from services.models import Service
from stylists.models import Stylist
from inventory.models import Product
from reviews.models import Review


def admin_required(view_func):
    """decorator: فقط مدیر"""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_admin:
            from django.shortcuts import redirect
            return redirect('accounts:login')
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
@admin_required
def dashboard(request):
    """داشبورد مدیریتی"""
    today = date.today()
    month_start = today.replace(day=1)
    
    # آمار کلی
    stats = {
        'total_customers': User.objects.filter(role='customer').count(),
        'total_stylists': Stylist.objects.count(),
        'total_appointments_today': Appointment.objects.filter(date=today).count(),
        'total_appointments_month': Appointment.objects.filter(date__gte=month_start).count(),
        'total_revenue_today': Appointment.objects.filter(
            date=today, status='completed'
        ).aggregate(total=Sum('price'))['total'] or 0,
        'total_revenue_month': Appointment.objects.filter(
            date__gte=month_start, status='completed'
        ).aggregate(total=Sum('price'))['total'] or 0,
        'pending_appointments': Appointment.objects.filter(status='pending').count(),
        'low_stock_products': Product.objects.filter(quantity__lte=5).count(),
    }

    # نمودار درآمد ۳۰ روز اخیر
    thirty_days_ago = today - timedelta(days=30)
    revenue_chart = Appointment.objects.filter(
        date__gte=thirty_days_ago, status='completed'
    ).values('date').annotate(revenue=Sum('price')).order_by('date')

    # پرطرفدارترین خدمات
    top_services = Service.objects.annotate(
        booking_count=Count('appointments')
    ).order_by('-booking_count')[:5]

    # عملکرد آرایشگران
    stylist_performance = Stylist.objects.annotate(
        completed=Count('appointments', filter=__import__('django.db.models', fromlist=['Q']).Q(appointments__status='completed')),
        revenue=Sum('appointments__price', filter=__import__('django.db.models', fromlist=['Q']).Q(appointments__status='completed'))
    ).order_by('-completed')

    # نوبت‌های امروز
    today_appointments = Appointment.objects.filter(
        date=today
    ).select_related('customer', 'stylist__user', 'service').order_by('start_time')

    context = {
        'stats': stats,
        'revenue_chart': list(revenue_chart),
        'top_services': top_services,
        'stylist_performance': stylist_performance,
        'today_appointments': today_appointments,
    }
    return render(request, 'reports/dashboard.html', context)


@login_required
@admin_required
def all_appointments(request):
    """لیست تمام نوبت‌ها"""
    from django.db.models import Q
    appointments = Appointment.objects.select_related('customer', 'stylist__user', 'service')
    
    status_filter = request.GET.get('status', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    if status_filter:
        appointments = appointments.filter(status=status_filter)
    if date_from:
        appointments = appointments.filter(date__gte=date_from)
    if date_to:
        appointments = appointments.filter(date__lte=date_to)
    
    appointments = appointments.order_by('-date', '-start_time')
    return render(request, 'reports/appointments.html', {'appointments': appointments})


@login_required
@admin_required
def manage_stylists(request):
    """مدیریت آرایشگران"""
    stylists = Stylist.objects.select_related('user').annotate(
        total_appointments=Count('appointments'),
        avg_rating=Avg('reviews__rating')
    )
    return render(request, 'reports/stylists.html', {'stylists': stylists})


@login_required
@admin_required
def manage_inventory(request):
    """مدیریت موجودی"""
    from inventory.models import Product, StockTransaction
    products = Product.objects.all().order_by('name')
    low_stock = products.filter(quantity__lte=5)
    return render(request, 'reports/inventory.html', {
        'products': products,
        'low_stock': low_stock
    })
