from datetime import date
from django.db import models
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from django.utils import timezone

# ==============================
# PLAN MODEL
# ==============================
class Plan(models.Model):
    name = models.CharField(max_length=50)
    slug = models.SlugField(unique=True)

    # Usage limits
    daily_limit = models.IntegerField(default=10)
    monthly_limit = models.IntegerField(default=300)
    is_unlimited = models.BooleanField(default=False)

    # Pricing
    price_monthly = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    price_yearly = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    # SaaS Feature Limits
    ai_generations = models.IntegerField(help_text="Use -1 for unlimited", default=-1)
    clients_limit = models.IntegerField(help_text="Use -1 for unlimited", default=-1)
    storage_gb = models.IntegerField(default=1)

    # Display flags
    is_popular = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


# ==============================
# SUBSCRIPTION MODEL
# ==============================
class Subscription(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    plan = models.ForeignKey(Plan, on_delete=models.SET_NULL, null=True)

    # Usage tracking
    daily_usage = models.IntegerField(default=0)
    monthly_usage = models.IntegerField(default=0)
    last_reset = models.DateField(default=date.today)

    def reset_usage_if_needed(self):
        today = date.today()
        if self.last_reset != today:
            self.daily_usage = 0
            self.monthly_usage = 0
            self.last_reset = today
            self.save()

    def __str__(self):
        return f"{self.user} - {self.plan}"


# ==============================
# USAGE COUNTER (AI / Storage)
# ==============================
class UsageCounter(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    daily_count = models.IntegerField(default=0)
    last_used = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.daily_count}"

    last_reset = models.DateField(null=True, blank=True)

    def reset_if_new_day(self):
        today = timezone.now().date()
        if self.last_reset != today:
            self.daily_count = 0
            self.last_reset = today
            self.save()

    def __str__(self):
        return f"{self.user.username} Usage"


# ==============================
# AUTO-CREATE SUBSCRIPTION + USAGE
# ==============================
@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_subscription(sender, instance, created, **kwargs):
    if created:
        starter = Plan.objects.filter(slug="starter").first()
        if starter:
            Subscription.objects.create(user=instance, plan=starter)

        UsageCounter.objects.create(user=instance)
