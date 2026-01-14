from subscriptions.models import Subscription

def has_premium(user):
    if not user.is_authenticated:
        return False

    sub = Subscription.objects.filter(user=user).select_related("plan").first()

    if not sub or not sub.plan:
        return False

    return sub.plan.is_premium
