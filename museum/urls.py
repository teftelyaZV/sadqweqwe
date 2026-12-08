"""Корневая конфигурация маршрутов проекта."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('gallery.urls')),
]
