from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages

from .models import Plan, Subscription


@login_required
def upgrade_plan(request, slug):
    plan = get_object_or_404(Plan, slug=slug, is_active=True)

    subscription, created = Subscription.objects.get_or_create(
        user=request.user,
        defaults={"plan": plan}
    )

    if not created:
        if subscription.plan == plan:
            messages.info(request, "You are already on this plan.")
            return redirect("pricing")

        subscription.plan = plan
        subscription.save()
        messages.success(request, f"Your plan has been upgraded to {plan.name}.")

    return redirect("dashboard")
