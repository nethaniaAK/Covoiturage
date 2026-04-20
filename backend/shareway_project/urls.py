"""
SHAREWAY — URLs principales
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # ── API v1 ──────────────────────────────────────────────
    path('api/auth/',          include('apps.accounts.urls')),
    path('api/trajets/',       include('apps.trajets.urls')),
    path('api/matching/',      include('apps.matching.urls')),
    path('api/messages/',      include('apps.messagerie.urls')),
    path('api/notifications/', include('apps.notifications.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
