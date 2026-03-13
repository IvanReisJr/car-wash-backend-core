"""
URL configuration for car_wash project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.http import HttpRequest
from django.http import JsonResponse
from django.urls import path, include

def index(_request: HttpRequest) -> JsonResponse:
    return JsonResponse(
        {
            "status": "ok",
            "endpoints": {
                "admin": "/admin/",
                "auth": "/api/auth/",
                "vendor": "/api/vendor/",
                "scheduling": "/api/scheduling/",
            },
        }
    )

urlpatterns = [
    path("", index),
    path("admin/", admin.site.urls),
    path("api/auth/", include("car_wash.apps.authentication.urls")),
    path("api/vendor/", include("car_wash.apps.vendor.urls")),
    path("api/scheduling/", include("car_wash.apps.scheduling.urls")),
]
