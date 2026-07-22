from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib import messages
from django.views.generic import CreateView
from django.contrib.auth.views import LoginView
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from .models import User, CustomerProfile
from .forms import CustomerRegisterForm, UserLoginForm, ProfileUpdateForm


class CustomerRegisterView(CreateView):
    model = User
    form_class = CustomerRegisterForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('accounts:login')

    def form_valid(self, form):
        user = form.save(commit=False)
        user.role = 'customer'
        user.birth_date = form.cleaned_data.get('birth_date')
        user.save()
        CustomerProfile.objects.create(user=user)
        messages.success(self.request, 'ثبت‌نام با موفقیت انجام شد. لطفاً وارد شوید.')
        return redirect(self.success_url)

    def form_invalid(self, form):
        messages.error(self.request, 'لطفاً خطاها را برطرف کنید.')
        return super().form_invalid(form)


class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    form_class = UserLoginForm

    def get_success_url(self):
        user = self.request.user
        if user.is_admin:
            return reverse_lazy('reports:dashboard')
        elif user.is_stylist:
            return reverse_lazy('appointments:stylist_calendar')
        else:
            return reverse_lazy('appointments:book')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'پروفایل با موفقیت به‌روزرسانی شد.')
            return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(instance=request.user)

    customer_profile = None
    if request.user.is_customer:
        customer_profile, _ = CustomerProfile.objects.get_or_create(user=request.user)

    return render(request, 'accounts/profile.html', {
        'form': form,
        'customer_profile': customer_profile
    })


def logout_view(request):
    logout(request)
    return redirect('accounts:login')
