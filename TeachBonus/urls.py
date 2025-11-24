"""
URL configuration for TeachBonus project.
"""

from django.contrib import admin
from django.urls import path, include
from config.config.registration.views import login_view, logout_view
from django.contrib.auth.decorators import login_required
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("config.urls")),
    path("login/", login_view, name="login"),
    path("logout/", login_required(logout_view) , name="logout"),
    
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)