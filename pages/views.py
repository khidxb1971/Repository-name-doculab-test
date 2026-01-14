from django.shortcuts import render
from subscriptions.models import Plan, Subscription


def pricing(request):
    plans = Plan.objects.filter(is_active=True)

    subscription = None
    if request.user.is_authenticated:
        subscription = Subscription.objects.filter(user=request.user).first()

    return render(request, "pricing.html", {
        "plans": plans,
        "subscription": subscription,
    })
