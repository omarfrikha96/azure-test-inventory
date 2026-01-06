from django.urls import path, include
from api.views import health

urlpatterns = [
    path("health/", health),
    path("api/", include("api.urls")),
]
