from django.urls import path
from .views import upgrade_plan

urlpatterns = [
    path("upgrade/<slug:slug>/", upgrade_plan, name="upgrade_plan"),
]
