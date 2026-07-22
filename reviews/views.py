from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Review
from appointments.models import Appointment

@login_required
def add_review(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id, customer=request.user, status='completed')
    if hasattr(appointment, 'review'):
        messages.warning(request, 'قبلاً نظر ثبت کرده‌اید.')
        return redirect('appointments:my_appointments')
    if request.method == 'POST':
        rating = request.POST.get('rating')
        comment = request.POST.get('comment', '')
        Review.objects.create(
            appointment=appointment,
            customer=request.user,
            stylist=appointment.stylist,
            rating=int(rating),
            comment=comment,
        )
        messages.success(request, 'نظر شما ثبت شد. پس از تأیید نمایش داده می‌شود.')
        return redirect('appointments:my_appointments')
    return render(request, 'reviews/add.html', {'appointment': appointment})
