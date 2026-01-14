from subscriptions.models import Subscription, UsageCounter

def usage_context(request):
    context = {
        "plan_name": "Free",
        "remaining_uses": None,
        "usage_left_banner": None,
    }

    if not request.user.is_authenticated:
        return context

    # Get subscription
    subscription = Subscription.objects.filter(user=request.user).select_related("plan").first()

    if subscription and subscription.plan:
        context["plan_name"] = subscription.plan.name
    else:
        context["plan_name"] = "Free"

    # Get usage counter
    usage = UsageCounter.objects.filter(user=request.user).first()
    if usage:
        DAILY_LIMIT = 10
        remaining = max(0, DAILY_LIMIT - usage.daily_count)
        context["remaining_uses"] = remaining
    else:
        context["remaining_uses"] = 10

    return context
