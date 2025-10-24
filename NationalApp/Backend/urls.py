"""
URL configuration for the Backend project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns

urlpatterns = [
    # Admin interface
    path('admin/', admin.site.urls),
]

# Add i18n_patterns for translation
urlpatterns += i18n_patterns(
    # Include MainApp URLs
    path('', include('MainApp.urls')),
)

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)