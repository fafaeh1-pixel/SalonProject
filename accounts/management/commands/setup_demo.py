"""
دستور راه‌اندازی اولیه سایت با داده‌های نمونه
اجرا: python manage.py setup_demo
"""
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont
import io, os


def make_avatar(initials, bg_color, text_color='#ffffff'):
    img = Image.new('RGB', (200, 200), color=bg_color)
    draw = ImageDraw.Draw(img)
    draw.ellipse([5, 5, 195, 195], fill=bg_color)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 65)
    except:
        try:
            font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 65)
        except:
            font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), initials, font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((200 - w) // 2, (200 - h) // 2 - 5), initials, fill=text_color, font=font)
    buf = io.BytesIO()
    img.save(buf, 'JPEG', quality=90)
    buf.seek(0)
    return buf.read()


def make_service_image(label, bg_color, text_color):
    img = Image.new('RGB', (400, 250), color=bg_color)
    draw = ImageDraw.Draw(img)
    # گرادیان ساده
    for y in range(250):
        alpha = int(255 * (1 - y / 500))
        r = int(int(bg_color[1:3], 16) * (1 - y/500) + 255 * (y/500))
        g = int(int(bg_color[3:5], 16) * (1 - y/500) + 255 * (y/500))
        b = int(int(bg_color[5:7], 16) * (1 - y/500) + 255 * (y/500))
        draw.line([(0, y), (400, y)], fill=(r, g, b))
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 45)
    except:
        try:
            font = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 45)
        except:
            font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), label, font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((400 - w) // 2, (250 - h) // 2), label, fill=text_color, font=font)
    buf = io.BytesIO()
    img.save(buf, 'JPEG', quality=90)
    buf.seek(0)
    return buf.read()


class Command(BaseCommand):
    help = 'راه‌اندازی اولیه سایت با داده‌های نمونه'

    def handle(self, *args, **kwargs):
        from accounts.models import User, CustomerProfile
        from services.models import ServiceCategory, Service
        from stylists.models import Stylist, WorkSchedule
        from django.core.files.base import ContentFile

        self.stdout.write('🚀 شروع راه‌اندازی...')

        # ۱. مدیر
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                'admin', 'admin@salon.com', 'admin123',
                first_name='مدیر', last_name='سیستم', role='admin'
            )
            self.stdout.write('✅ مدیر ساخته شد (admin/admin123)')
        else:
            self.stdout.write('⚠️  مدیر از قبل وجود دارد')

        # ۲. دسته‌بندی خدمات
        categories_data = [
            ('رنگ مو', 'fas fa-paint-brush', 0, '#c27ba0', 'COLOR'),
            ('کوتاهی مو', 'fas fa-cut', 1, '#a0537e', 'CUT'),
            ('آرایش', 'fas fa-magic', 2, '#7b1fa2', 'MAKE'),
            ('ناخن', 'fas fa-hand-sparkles', 3, '#3949ab', 'NAIL'),
            ('مراقبت پوست', 'fas fa-spa', 4, '#00838f', 'SKIN'),
            ('مژه و ابرو', 'fas fa-eye', 5, '#ad1457', 'EYE'),
        ]
        cats = {}
        for name, icon, order, color, label in categories_data:
            cat, _ = ServiceCategory.objects.get_or_create(
                name=name,
                defaults={'icon': icon, 'order': order, 'is_active': True}
            )
            # عکس دسته‌بندی
            img_data = make_service_image(label, color, '#ffffff')
            cats[name] = cat
        self.stdout.write(f'✅ {len(cats)} دسته‌بندی ساخته شد')

        # ۳. خدمات
        services_data = [
            ('رنگ مو', 'رنگ کامل مو', 120, 350000, True),
            ('رنگ مو', 'هایلایت و مش', 150, 500000, False),
            ('رنگ مو', 'بالیاژ', 180, 700000, True),
            ('رنگ مو', 'دکلره', 120, 450000, False),
            ('کوتاهی مو', 'کوتاهی ساده', 30, 80000, False),
            ('کوتاهی مو', 'کوتاهی + فرم‌دهی', 60, 150000, False),
            ('کوتاهی مو', 'شینیون عروس', 90, 350000, True),
            ('کوتاهی مو', 'بافت مو', 60, 200000, False),
            ('آرایش', 'آرایش عروس', 180, 800000, True),
            ('آرایش', 'آرایش روزانه', 60, 250000, False),
            ('آرایش', 'آرایش مجلسی', 90, 400000, False),
            ('ناخن', 'مانیکور ژل', 60, 180000, False),
            ('ناخن', 'پدیکور', 60, 150000, False),
            ('ناخن', 'طراحی ناخن', 45, 120000, False),
            ('مراقبت پوست', 'پاکسازی پوست', 90, 300000, False),
            ('مراقبت پوست', 'ماسک درمانی', 60, 200000, False),
            ('مراقبت پوست', 'مزوتراپی', 60, 500000, True),
            ('مژه و ابرو', 'لیفت مژه', 60, 450000, True),
            ('مژه و ابرو', 'لمینیشن ابرو', 45, 350000, False),
            ('مژه و ابرو', 'هنا ابرو', 30, 200000, False),
            ('مژه و ابرو', 'اکستنشن مژه', 90, 600000, True),
        ]
        for cat_name, name, dur, price, featured in services_data:
            Service.objects.get_or_create(
                name=name,
                defaults={
                    'category': cats[cat_name],
                    'duration': dur,
                    'price': price,
                    'loyalty_points': 10,
                    'is_active': True,
                    'is_featured': featured,
                }
            )
        self.stdout.write(f'✅ {len(services_data)} خدمت ساخته شد')

        # ۴. آرایشگران
        stylists_info = [
            {
                'username': 'sara', 'first_name': 'سارا', 'last_name': 'احمدی',
                'phone': '09111111111', 'exp': 5,
                'bio': 'متخصص رنگ و مش با ۵ سال تجربه در سالن‌های معتبر تهران',
                'rating': 4.8, 'reviews': 32,
                'specialties': ['رنگ مو', 'کوتاهی مو'],
                'initials': 'SA', 'bg': '#c27ba0',
            },
            {
                'username': 'maryam', 'first_name': 'مریم', 'last_name': 'حسینی',
                'phone': '09222222222', 'exp': 8,
                'bio': 'متخصص آرایش عروس و مراقبت پوست — بیش از ۸ سال سابقه',
                'rating': 4.9, 'reviews': 45,
                'specialties': ['آرایش', 'مراقبت پوست'],
                'initials': 'MH', 'bg': '#a0537e',
            },
            {
                'username': 'neda', 'first_name': 'ندا', 'last_name': 'رضایی',
                'phone': '09333333333', 'exp': 3,
                'bio': 'متخصص ناخن و طراحی — مانیکور و پدیکور تخصصی',
                'rating': 4.7, 'reviews': 28,
                'specialties': ['ناخن', 'کوتاهی مو'],
                'initials': 'NR', 'bg': '#e8a0bf',
            },
            {
                'username': 'leila', 'first_name': 'لیلا', 'last_name': 'محمدی',
                'phone': '09444444444', 'exp': 6,
                'bio': 'متخصص لیفت مژه و لمینیشن ابرو — ۶ سال تجربه',
                'rating': 4.8, 'reviews': 19,
                'specialties': ['مژه و ابرو'],
                'initials': 'LM', 'bg': '#ad1457',
            },
            {
                'username': 'zahra', 'first_name': 'زهرا', 'last_name': 'کریمی',
                'phone': '09555555555', 'exp': 4,
                'bio': 'متخصص رنگ مو و بالیاژ — فارغ‌التحصیل آموزشگاه معتبر',
                'rating': 4.6, 'reviews': 15,
                'specialties': ['رنگ مو'],
                'initials': 'ZK', 'bg': '#7b1fa2',
            },
        ]

        for info in stylists_info:
            if not User.objects.filter(username=info['username']).exists():
                u = User.objects.create_user(
                    username=info['username'], password='stylist123',
                    first_name=info['first_name'], last_name=info['last_name'],
                    phone=info['phone'], role='stylist'
                )
                # عکس پروفایل
                avatar_data = make_avatar(info['initials'], info['bg'])
                u.avatar.save(f"avatars/{info['username']}.jpg", ContentFile(avatar_data), save=True)

                s = Stylist.objects.create(
                    user=u,
                    experience_years=info['exp'],
                    bio=info['bio'],
                    rating=info['rating'],
                    total_reviews=info['reviews'],
                    is_available=True
                )
                # تخصص‌ها
                for cat_name in info['specialties']:
                    services = Service.objects.filter(category__name=cat_name)
                    s.specialties.add(*services)

                # برنامه کاری (شنبه تا پنج‌شنبه)
                for day in range(6):
                    WorkSchedule.objects.create(
                        stylist=s, day_of_week=day,
                        start_time='09:00', end_time='18:00', is_off=False
                    )
                self.stdout.write(f'  ✅ آرایشگر {info["first_name"]} {info["last_name"]} ساخته شد')
            else:
                # فقط عکس و bio آپدیت کن
                u = User.objects.get(username=info['username'])
                if not u.avatar:
                    avatar_data = make_avatar(info['initials'], info['bg'])
                    u.avatar.save(f"avatars/{info['username']}.jpg", ContentFile(avatar_data), save=True)
                try:
                    s = Stylist.objects.get(user=u)
                    s.bio = info['bio']
                    s.rating = info['rating']
                    s.total_reviews = info['reviews']
                    s.save()
                    for cat_name in info['specialties']:
                        services = Service.objects.filter(category__name=cat_name)
                        s.specialties.add(*services)
                except Stylist.DoesNotExist:
                    pass
                self.stdout.write(f'  ⚠️  {info["first_name"]} از قبل وجود دارد — آپدیت شد')

        self.stdout.write(self.style.SUCCESS('\n🎉 راه‌اندازی کامل شد!'))
        self.stdout.write('━' * 40)
        self.stdout.write('🔑 اطلاعات ورود:')
        self.stdout.write('   مدیر:     admin / admin123')
        self.stdout.write('   آرایشگر:  sara / stylist123')
        self.stdout.write('━' * 40)
        self.stdout.write('🌐 آدرس سایت: http://127.0.0.1:8000')
