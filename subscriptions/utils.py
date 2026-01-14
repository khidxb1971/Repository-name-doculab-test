from django.shortcuts import redirect
from functools import wraps
from .models import Subscription
from datetime import date
from subscriptions.models import UsageCounter
from django.contrib import messages
from django.shortcuts import redirect

def enforce_daily_limit(request, limit=10):
    """
    Returns:
        None -> continue normally
        Redirect -> stops execution and redirects user
    """

    if not request.user.is_authenticated:
        return None   # Guest users handled separately if needed

    from subscriptions.models import UsageCounter
    counter, _ = UsageCounter.objects.get_or_create(user=request.user)

    if counter.daily_count >= limit:
        messages.error(request, "Daily limit reached. Upgrade to continue.")
        return redirect("pricing")

    return None


def reset_daily_usage(user):
    """
    Ensures a user's daily usage resets once per day.
    Returns the updated UsageCounter instance.
    """

    counter, created = UsageCounter.objects.get_or_create(user=user)

    today = date.today()

    if counter.last_used != str(today):
        counter.daily_count = 0
        counter.last_used = str(today)
        counter.save()

    return counter

def get_remaining_uses(counter, limit=10):
    """
    Safely return how many daily uses are left.
    """
    if not counter:
        return limit

    remaining = limit - counter.daily_count
    return remaining if remaining > 0 else 0


def increment_usage(user):
    """
    Increment daily usage count safely
    """
    counter, _ = UsageCounter.objects.get_or_create(user=user)
    counter.daily_count += 1
    counter.last_used = str(date.today())
    counter.save()


def check_usage(request):
    """
    Returns True if user is allowed to use a tool.
    Returns False if usage limit reached.
    """

    # Guest users currently allowed
    if not request.user.is_authenticated:
        return True

    # If subscription missing allow gracefully
    try:
        sub = request.user.subscription
    except Subscription.DoesNotExist:
        return True

    # Reset if day changed
    sub.reset_usage_if_needed()

    if not sub.plan:
        return True

    plan = sub.plan

    # Unlimited → always allowed
    if plan.is_unlimited:
        return True

    # Daily limit check
    if sub.daily_usage >= plan.daily_limit:
        return False

    # Monthly limit check
    if sub.monthly_usage >= plan.monthly_limit:
        return False

    return True


def usage_required(view_func):
    """
    Decorator wrapper for tool views.
    If over limit → redirect to pricing.
    """

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not check_usage(request):
            return redirect("/pricing/?limit_reached=1")
        return view_func(request, *args, **kwargs)

    return wrapper
