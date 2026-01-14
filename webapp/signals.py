from django.dispatch import receiver
from allauth.socialaccount.signals import social_account_added, social_account_updated
from allauth.socialaccount.models import SocialAccount

from .models import UserProfile
from subscriptions.models import Subscription, Plan, UsageCounter


def assign_free_plan_if_needed(user):
    """
    Ensures every authenticated user always has:
    - UserProfile
    - Subscription (Free plan by default)
    - UsageCounter
    """

    # Ensure Profile
    profile, _ = UserProfile.objects.get_or_create(user=user)

    # Auto-create Free Subscription if missing
    subscription_exists = Subscription.objects.filter(user=user).exists()
    if not subscription_exists:
        free_plan = Plan.objects.filter(name__iexact="Free").first()
        if free_plan:
            Subscription.objects.create(user=user, plan=free_plan)

    # Ensure usage counter exists
    UsageCounter.objects.get_or_create(user=user)


def update_google_profile(user):
    """
    Pulls Google profile info and stores full name + picture
    """
    social = SocialAccount.objects.filter(user=user, provider="google").first()
    if not social:
        return

    data = social.extra_data
    profile, _ = UserProfile.objects.get_or_create(user=user)

    profile.full_name = data.get("name")
    profile.profile_image = data.get("picture")
    profile.save()


def handle_google_user(user):
    update_google_profile(user)
    assign_free_plan_if_needed(user)


@receiver(social_account_added)
def google_account_created(request, sociallogin, **kwargs):
    handle_google_user(sociallogin.user)


@receiver(social_account_updated)
def google_account_updated(request, sociallogin, **kwargs):
    handle_google_user(sociallogin.user)
