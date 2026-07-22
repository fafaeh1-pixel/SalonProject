from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from datetime import datetime, timedelta, date
from .models import Appointment, PreServiceForm
from services.models import Service, ServiceCategory
from stylists.models import Stylist, WorkSchedule, DayOff
from accounts.models import CustomerProfile
from loyalty.models import LoyaltyTransaction, Campaign
import requests as http_requests



# ─── تنظیمات زرین‌پال ────────────────────────────────────────────
ZARINPAL_MERCHANT   = 'xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx'
ZARINPAL_REQUEST    = 'https://sandbox.zarinpal.com/pg/v4/payment/request.json'
ZARINPAL_VERIFY     = 'https://sandbox.zarinpal.com/pg/v4/payment/verify.json'
ZARINPAL_STARTPAY   = 'https://sandbox.zarinpal.com/pg/StartPay/{}'



# ─── تعریف خدمات هاردکد (مشترک بین توابع) ───────────────────────
HARDCODED_SERVICES = {
    'nail1': {'name': 'کاشت ناخن',      'price': 250000,  'duration': 90,  'loyalty_points': 10, 'cat': 'nail'},
    'nail2': {'name': 'مانیکور',         'price': 120000,  'duration': 45,  'loyalty_points': 5,  'cat': 'nail'},
    'nail3': {'name': 'پدیکور',          'price': 150000,  'duration': 60,  'loyalty_points': 6,  'cat': 'nail'},
    'nail4': {'name': 'لمینت ناخن',      'price': 200000,  'duration': 75,  'loyalty_points': 8,  'cat': 'nail'},
    'nail5': {'name': 'کف‌سابی',         'price': 180000,  'duration': 60,  'loyalty_points': 7,  'cat': 'nail'},
    'nail6': {'name': 'ژل ناخن',         'price': 220000,  'duration': 80,  'loyalty_points': 9,  'cat': 'nail'},
    'lash1': {'name': 'لیفت مژه',        'price': 300000,  'duration': 60,  'loyalty_points': 12, 'cat': 'lash'},
    'lash2': {'name': 'لمینت مژه',       'price': 350000,  'duration': 75,  'loyalty_points': 14, 'cat': 'lash'},
    'lash3': {'name': 'اکستنشن مژه',     'price': 420000,  'duration': 90,  'loyalty_points': 17, 'cat': 'lash'},
    'lash4': {'name': 'رنگ مژه',         'price': 180000,  'duration': 45,  'loyalty_points': 7,  'cat': 'lash'},
    'brow1': {'name': 'لیفت ابرو',       'price': 280000,  'duration': 60,  'loyalty_points': 11, 'cat': 'brow'},
    'brow2': {'name': 'لمینت ابرو',      'price': 320000,  'duration': 70,  'loyalty_points': 13, 'cat': 'brow'},
    'brow3': {'name': 'هاشور ابرو',      'price': 1500000, 'duration': 120, 'loyalty_points': 60, 'cat': 'brow'},
    'brow4': {'name': 'بندانداختن ابرو', 'price': 80000,   'duration': 20,  'loyalty_points': 3,  'cat': 'brow'},
}


CATEGORY_LABELS = {'nail': 'ناخن', 'lash': 'مژه', 'brow': 'ابرو'}

# ─── آرایشگرهای هاردکد ───────────────────────────────────────────
HARDCODED_STYLISTS = {
    1:  {'name': 'زهرا احمدی',     'spec': 'nail'},
    2:  {'name': 'سارا رضایی',     'spec': 'nail'},
    3:  {'name': 'مریم کریمی',     'spec': 'nail'},
    4:  {'name': 'فاطمه محمدی',    'spec': 'nail'},
    5:  {'name': 'نگار حسینی',     'spec': 'nail'},
    6:  {'name': 'پریسا صادقی',    'spec': 'nail'},
    7:  {'name': 'لیلا موسوی',     'spec': 'lash'},
    8:  {'name': 'ریحانه هاشمی',   'spec': 'lash'},
    9:  {'name': 'شیرین علوی',     'spec': 'lash'},
    10: {'name': 'آتنا جعفری',     'spec': 'lash'},
    11: {'name': 'دلارام نجفی',    'spec': 'lash'},
    12: {'name': 'یاسمن رستمی',    'spec': 'lash'},
    13: {'name': 'مهسا بهرامی',    'spec': 'lash'},
    14: {'name': 'نیلوفر فراهانی', 'spec': 'lash'},
    15: {'name': 'سحر کمالی',      'spec': 'lash'},
    16: {'name': 'هانیه طاهری',    'spec': 'lash'},
    17: {'name': 'گلناز زارعی',    'spec': 'brow'},
    18: {'name': 'ترانه شریفی',    'spec': 'brow'},
}


class _FakeService:
    """شیء موقت برای خدمات هاردکد که در دیتابیس نیستند"""
    def __init__(self, d):
        self.id             = None
        self.name           = d['name']
        self.final_price    = d['price']
        self.duration       = d['duration']
        self.loyalty_points = d['loyalty_points']
        self.cat            = d['cat']



def _resolve_service(service_id):
    """
    service_id رو به شیء service تبدیل می‌کنه.
    اگه هاردکد باشه → _FakeService
    اگه عددی باشه → از دیتابیس
    برمی‌گردونه: (service, is_hardcoded) یا (None, False)
    """
    if not str(service_id).isdigit():
        if service_id in HARDCODED_SERVICES:
            return _FakeService(HARDCODED_SERVICES[service_id]), True
        return None, False
    try:
        return Service.objects.get(id=int(service_id)), False
    except (Service.DoesNotExist, ValueError):
        return None, False


def _resolve_stylist(stylist_id):
    """
    stylist_id رو به شیء stylist تبدیل می‌کنه.
    اول دیتابیس چک می‌کنه، اگه نبود از HARDCODED_STYLISTS برمی‌گردونه.
    برمی‌گردونه: (stylist, is_fake) یا (None, False)
    """
    try:
        sid = int(stylist_id)
    except (ValueError, TypeError):
        return None, False

    try:
        return Stylist.objects.get(id=sid), False
    except Stylist.DoesNotExist:
        pass

    if sid in HARDCODED_STYLISTS:
        d = HARDCODED_STYLISTS[sid]
        fake = type('FakeStylist', (), {
            'id':           sid,
            'spec':         d['spec'],
            'is_available': True,
            'specialties':  None,
            'user': type('FakeUser', (), {
                'get_full_name': lambda s: d['name'],
                'phone_number': '',
                'email': '',
            })(),
        })()
        return fake, True

    return None, False



# ─── تابع محاسبه اسلات‌های خالی ─────────────────────────────────
def get_available_slots(stylist, service_date, service):
    day_of_week = service_date.weekday()
    day_mapping = {0: 2, 1: 3, 2: 4, 3: 5, 4: 6, 5: 0, 6: 1}
    shamsi_day  = day_mapping[day_of_week]


    try:
        schedule = WorkSchedule.objects.get(
            stylist=stylist, day_of_week=shamsi_day, is_off=False
        )
    except WorkSchedule.DoesNotExist:
        return []


    if DayOff.objects.filter(stylist=stylist, date=service_date).exists():
        return []


    slots   = []
    current = datetime.combine(service_date, schedule.start_time)
    end     = datetime.combine(service_date, schedule.end_time)
    duration = timedelta(minutes=service.duration)


    while current + duration <= end:
        slot_start = current.time()
        slot_end   = (current + duration).time()
        conflict   = Appointment.objects.filter(
            stylist=stylist,
            date=service_date,
            start_time__lt=slot_end,
            end_time__gt=slot_start,
            status__in=['pending', 'confirmed', 'in_progress']
        ).exists()
        if not conflict:
            slots.append({
                'start': slot_start.strftime('%H:%M'),
                'end':   slot_end.strftime('%H:%M')
            })
        current += timedelta(minutes=30)


    return slots



# ─── صفحه رزرو ───────────────────────────────────────────────────
@login_required
def book_appointment(request):
    categories = ServiceCategory.objects.filter(is_active=True)
    stylists   = Stylist.objects.filter(
        is_available=True
    ).select_related('user').prefetch_related('specialties__category')
    return render(request, 'appointments/book.html', {
        'categories': categories,
        'stylists':   stylists,
        'today':      date.today().isoformat(),
    })



# ─── API خدمات ───────────────────────────────────────────────────
@login_required
def get_services_by_category(request, category_id):
    services = Service.objects.filter(category_id=category_id, is_active=True)
    data = [
        {
            'id':       s.id,
            'name':     s.name,
            'price':    str(s.final_price),
            'duration': s.duration
        }
        for s in services
    ]
    return JsonResponse({'services': data})



# ─── API اسلات‌های خالی ──────────────────────────────────────────
@login_required
def get_available_times(request):
    stylist_id = request.GET.get('stylist_id')
    service_id = request.GET.get('service_id')
    date_str   = request.GET.get('date')


    if not all([stylist_id, service_id, date_str]):
        return JsonResponse({'slots': [], 'error': 'پارامترها ناقص است'})


    # اگر service_id عددی نیست (nail1، lash2 و ...)
    if not str(service_id).isdigit():
        try:
            stylist, stylist_is_fake = _resolve_stylist(stylist_id)
            if stylist is None:
                raise ValueError('stylist not found')

            service_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            if service_date < date.today():
                return JsonResponse({'slots': [], 'error': 'تاریخ گذشته است'})

            if stylist_is_fake:
                default_slots = [
                    {'start': '09:00', 'end': '10:00'},
                    {'start': '10:30', 'end': '11:30'},
                    {'start': '12:00', 'end': '13:00'},
                    {'start': '14:00', 'end': '15:00'},
                    {'start': '15:30', 'end': '16:30'},
                    {'start': '17:00', 'end': '18:00'},
                ]
                return JsonResponse({'slots': default_slots})

            class _TempService:
                duration = 60

            slots = get_available_slots(stylist, service_date, _TempService())
            return JsonResponse({'slots': slots})
        except Exception:
            default_slots = [
                {'start': '09:00', 'end': '10:00'},
                {'start': '10:30', 'end': '11:30'},
                {'start': '12:00', 'end': '13:00'},
                {'start': '14:00', 'end': '15:00'},
                {'start': '15:30', 'end': '16:30'},
                {'start': '17:00', 'end': '18:00'},
            ]
            return JsonResponse({'slots': default_slots})


    try:
        stylist_id_int = int(stylist_id)
        service_id_int = int(service_id)
    except ValueError:
        return JsonResponse({'slots': [], 'error': 'پارامتر نامعتبر'})


    stylist, stylist_is_fake = _resolve_stylist(stylist_id)
    if stylist is None:
        return JsonResponse({'slots': [], 'error': 'آرایشگر یافت نشد'})

    if stylist_is_fake:
        default_slots = [
            {'start': '09:00', 'end': '10:00'},
            {'start': '10:30', 'end': '11:30'},
            {'start': '12:00', 'end': '13:00'},
            {'start': '14:00', 'end': '15:00'},
            {'start': '15:30', 'end': '16:30'},
            {'start': '17:00', 'end': '18:00'},
        ]
        return JsonResponse({'slots': default_slots})

    service      = get_object_or_404(Service, id=service_id_int)
    service_date = datetime.strptime(date_str, '%Y-%m-%d').date()


    if service_date < date.today():
        return JsonResponse({'slots': [], 'error': 'تاریخ گذشته است'})


    slots = get_available_slots(stylist, service_date, service)
    return JsonResponse({'slots': slots})



# ─── تأیید رزرو (قبل از پرداخت) ─────────────────────────────────
@login_required
def confirm_booking(request):
    if request.method != 'POST':
        return redirect('appointments:book')


    stylist_id    = request.POST.get('stylist_id', '').strip()
    service_id    = request.POST.get('service_id', '').strip()
    date_str      = request.POST.get('date', '').strip()
    time_str      = request.POST.get('time', '').strip()
    notes         = request.POST.get('notes', '')
    discount_code = request.POST.get('discount_code', '')


    if not all([stylist_id, service_id, date_str, time_str]):
        messages.error(request, 'لطفاً تمام مراحل را کامل کنید.')
        return redirect('appointments:book')


    # ── دریافت آرایشگر ───────────────────────────────────────────
    stylist, stylist_is_fake = _resolve_stylist(stylist_id)
    if stylist is None:
        messages.error(request, 'آرایشگر انتخاب‌شده در سیستم یافت نشد.')
        return redirect('appointments:book')


    # ── دریافت خدمت ──────────────────────────────────────────────
    service, is_hardcoded = _resolve_service(service_id)
    if service is None:
        messages.error(request, 'خدمت انتخابی در سیستم یافت نشد.')
        return redirect('appointments:book')


    price = service.final_price


    # ── بررسی تطابق تخصص آرایشگر با خدمت ────────────────────────
    if is_hardcoded:
        if stylist_is_fake:
            stylist_cat = HARDCODED_STYLISTS[int(stylist_id)]['spec']
            if stylist_cat != service.cat:
                svc_label     = CATEGORY_LABELS.get(service.cat, service.cat)
                stylist_label = CATEGORY_LABELS.get(stylist_cat, stylist_cat)
                messages.error(
                    request,
                    f'⚠️ خدمت «{service.name}» در حوزه {svc_label} است، '
                    f'اما {stylist.user.get_full_name()} متخصص {stylist_label} است. '
                    f'لطفاً آرایشگر مناسب انتخاب کنید.'
                )
                return redirect('appointments:book')
        else:
            try:
                stylist_specs = list(
                    stylist.specialties.values_list('category__slug', flat=True)
                )
            except Exception:
                stylist_specs = []

            if stylist_specs and service.cat not in stylist_specs:
                svc_label    = CATEGORY_LABELS.get(service.cat, service.cat)
                stylist_name = stylist.user.get_full_name()
                messages.error(
                    request,
                    f'⚠️ خدمت «{service.name}» در حوزه {svc_label} است، '
                    f'اما {stylist_name} در این تخصص فعال نیست. '
                    f'لطفاً آرایشگر مناسب انتخاب کنید.'
                )
                return redirect('appointments:book')


    # ── محاسبه زمان ──────────────────────────────────────────────
    try:
        appointment_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        start_time       = datetime.strptime(time_str, '%H:%M').time()
    except ValueError:
        messages.error(request, 'تاریخ یا ساعت انتخابی معتبر نیست.')
        return redirect('appointments:book')


    end_time = (
        datetime.combine(appointment_date, start_time) +
        timedelta(minutes=service.duration)
    ).time()


    # ── کد تخفیف ─────────────────────────────────────────────────
    discount_amount = 0
    if discount_code:
        try:
            campaign = Campaign.objects.get(
                code=discount_code,
                is_active=True,
                start_date__lte=appointment_date,
                end_date__gte=appointment_date
            )
            if campaign.used_count < campaign.max_uses:
                if campaign.discount_type == 'percent':
                    discount_amount = price * campaign.discount_value / 100
                else:
                    discount_amount = campaign.discount_value
                campaign.used_count += 1
                campaign.save()
            else:
                messages.warning(request, 'ظرفیت استفاده از این کد تخفیف پر شده است.')
        except Campaign.DoesNotExist:
            messages.warning(request, 'کد تخفیف نامعتبر است.')


    # ── ذخیره موقت در session ─────────────────────────────────────
    request.session['pending_booking'] = {
        'stylist_id':      str(stylist_id),
        'service_id':      str(service_id),
        'service_name':    service.name,
        'date':            date_str,
        'start_time':      time_str,
        'end_time':        end_time.strftime('%H:%M'),
        'notes':           notes,
        'price':           str(price),
        'discount_amount': str(int(discount_amount)),
        'is_hardcoded':    is_hardcoded,
        'stylist_is_fake': stylist_is_fake,
        'loyalty_points':  service.loyalty_points,
    }


    final_price = int(price) - int(discount_amount)


    return render(request, 'appointments/payment.html', {
        'stylist':         stylist,
        'service':         service,
        'date':            appointment_date,
        'start_time':      start_time,
        'price':           price,
        'discount_amount': discount_amount,
        'final_price':     final_price,
        'notes':           notes,
    })



# ─── درگاه پرداخت ────────────────────────────────────────────────
@login_required
def payment_gateway(request):
    booking = request.session.get('pending_booking')
    if not booking:
        messages.error(request, 'اطلاعات رزرو یافت نشد.')
        return redirect('appointments:book')


    # خدمت رو resolve می‌کنیم (هاردکد یا دیتابیس)
    service, _ = _resolve_service(booking['service_id'])
    if service is None:
        messages.error(request, 'خدمت رزرو‌شده یافت نشد.')
        return redirect('appointments:book')


    final_price = int(float(booking['price'])) - int(float(booking['discount_amount']))


    callback_url = request.build_absolute_uri('/appointments/payment/callback/')
    try:
        data = {
            'merchant_id':  ZARINPAL_MERCHANT,
            'amount':       final_price * 10,
            'description':  f'رزرو {service.name}',
            'callback_url': callback_url,
            'metadata': {
                'mobile': getattr(request.user, 'phone_number', ''),
                'email':  request.user.email,
            }
        }
        resp   = http_requests.post(ZARINPAL_REQUEST, json=data, timeout=8)
        result = resp.json()
        if result.get('data', {}).get('code') == 100:
            authority = result['data']['authority']
            return redirect(ZARINPAL_STARTPAY.format(authority))
    except Exception:
        pass


    return render(request, 'appointments/gateway.html', {
        'booking':     booking,
        'service':     service,
        'final_price': final_price,
    })



# ─── بازگشت از درگاه ─────────────────────────────────────────────
@login_required
def payment_callback(request):
    booking = request.session.get('pending_booking')
    if not booking:
        messages.error(request, 'خطا در پردازش پرداخت.')
        return redirect('appointments:book')


    status    = request.GET.get('Status') or request.GET.get('status', '')
    authority = request.GET.get('Authority', '')


    if status not in ['OK', 'success']:
        messages.error(request, 'پرداخت توسط شما لغو شد یا ناموفق بود.')
        return redirect('appointments:book')


    final_price = int(float(booking['price'])) - int(float(booking['discount_amount']))


    if authority:
        try:
            resp   = http_requests.post(ZARINPAL_VERIFY, json={
                'merchant_id': ZARINPAL_MERCHANT,
                'amount':      final_price * 10,
                'authority':   authority,
            }, timeout=8)
            result = resp.json()
            code   = result.get('data', {}).get('code')
            if code not in [100, 101]:
                messages.error(request, 'تأیید پرداخت ناموفق بود.')
                return redirect('appointments:book')
        except Exception:
            pass


    stylist, stylist_is_fake = _resolve_stylist(booking['stylist_id'])
    if stylist is None:
        messages.error(request, 'خطا در بازیابی اطلاعات آرایشگر.')
        return redirect('appointments:book')

    service, _   = _resolve_service(booking['service_id'])
    if service is None:
        messages.error(request, 'خطا در بازیابی اطلاعات خدمت.')
        return redirect('appointments:book')


    appointment_date = datetime.strptime(booking['date'], '%Y-%m-%d').date()
    start_time       = datetime.strptime(booking['start_time'], '%H:%M').time()
    end_time         = datetime.strptime(booking['end_time'],   '%H:%M').time()


    # برای خدمات هاردکد service.id نداریم → service رو None می‌ذاریم
    # برای آرایشگرهای هاردکد stylist.id واقعی نیست → stylist رو None می‌ذاریم
    appointment = Appointment.objects.create(
        customer=request.user,
        stylist=None if stylist_is_fake else stylist,
        service=None if booking.get('is_hardcoded') else service,
        date=appointment_date,
        start_time=start_time,
        end_time=end_time,
        price=booking['price'],
        discount_amount=booking['discount_amount'],
        notes=booking['notes'],
        status='confirmed',
        payment_status='paid',
    )


    loyalty_points = int(booking.get('loyalty_points', 0))
    profile, _     = CustomerProfile.objects.get_or_create(user=request.user)
    profile.loyalty_points += loyalty_points
    profile.save()


    LoyaltyTransaction.objects.create(
        user=request.user,
        transaction_type='earn',
        points=loyalty_points,
        description=f'کسب امتیاز از خدمت {booking["service_name"]}'
    )


    del request.session['pending_booking']
    messages.success(request, f'پرداخت موفق! نوبت شما ثبت شد. کد رزرو: #{appointment.id}')
    return redirect('appointments:my_appointments')



# ─── نوبت‌های من ──────────────────────────────────────────────────
@login_required
def my_appointments(request):
    appointments = Appointment.objects.filter(
        customer=request.user
    ).select_related('stylist__user', 'service').order_by('-date', '-start_time')
    return render(request, 'appointments/my_appointments.html', {
        'appointments': appointments
    })



# ─── لغو نوبت ────────────────────────────────────────────────────
@login_required
def cancel_appointment(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk, customer=request.user)
    if appointment.status in ['pending', 'confirmed']:
        appointment.status = 'cancelled'
        appointment.save()
        messages.success(request, 'نوبت لغو شد.')
    else:
        messages.error(request, 'امکان لغو این نوبت وجود ندارد.')
    return redirect('appointments:my_appointments')



# ─── تقویم آرایشگر ───────────────────────────────────────────────
@login_required
def stylist_calendar(request):
    if not request.user.is_stylist:
        return redirect('/')
    stylist = get_object_or_404(Stylist, user=request.user)
    today   = date.today()
    appointments = Appointment.objects.filter(
        stylist=stylist,
        date__gte=today,
        status__in=['confirmed', 'in_progress']
    ).select_related('customer', 'service').order_by('date', 'start_time')
    return render(request, 'appointments/stylist_calendar.html', {
        'appointments': appointments,
        'stylist':      stylist
    })



# ─── آپدیت وضعیت نوبت ────────────────────────────────────────────
@login_required
def update_appointment_status(request, pk):
    if not request.user.is_stylist:
        return JsonResponse({'error': 'Unauthorized'}, status=403)


    appointment   = get_object_or_404(Appointment, pk=pk, stylist__user=request.user)
    new_status    = request.POST.get('status')
    stylist_notes = request.POST.get('notes', '')


    if new_status in ['in_progress', 'completed', 'no_show']:
        appointment.status = new_status
        if stylist_notes:
            appointment.stylist_notes = stylist_notes
        appointment.save()


        if new_status == 'completed':
            profile, _ = CustomerProfile.objects.get_or_create(user=appointment.customer)
            profile.total_visits += 1
            profile.total_spent  += appointment.final_price
            profile.save()


        messages.success(request, 'وضعیت نوبت به‌روزرسانی شد.')


    return redirect('appointments:stylist_calendar')
