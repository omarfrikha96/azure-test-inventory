from django.urls import path
from .views import whoami, list_vms

urlpatterns = [
    path("whoami/", whoami),
    path("vms/", list_vms),
]
