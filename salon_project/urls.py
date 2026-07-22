from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(url='/appointments/book/', permanent=False), name='home'),
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('appointments/', include('appointments.urls', namespace='appointments')),
    path('services/', include('services.urls', namespace='services')),
    path('stylists/', include('stylists.urls', namespace='stylists')),
    path('reports/', include('reports.urls', namespace='reports')),
    path('inventory/', include('inventory.urls', namespace='inventory')),
    path('loyalty/', include('loyalty.urls', namespace='loyalty')),
    path('reviews/', include('reviews.urls', namespace='reviews')),
]

# نمایش فایل‌های media و static در حالت DEBUG (بدون نیاز به اینترنت)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
