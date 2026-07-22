from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import LoyaltyTransaction, Campaign
from accounts.models import CustomerProfile

@login_required
def loyalty_dashboard(request):
    profile, _ = CustomerProfile.objects.get_or_create(user=request.user)
    transactions = LoyaltyTransaction.objects.filter(user=request.user).order_by('-created_at')[:20]
    campaigns = Campaign.objects.filter(is_active=True)
    return render(request, 'loyalty/dashboard.html', {
        'profile': profile,
        'transactions': transactions,
        'campaigns': campaigns,
    })
