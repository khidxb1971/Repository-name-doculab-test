from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),

    # Social Login
    path("accounts/", include("allauth.urls")),

    # Your APP Routes
    path("", include("pages.urls")),
    path("", include("subscriptions.urls")),
    path("", include("webapp.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
