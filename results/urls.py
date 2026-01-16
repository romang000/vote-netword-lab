from django.urls import path
from .views import dashboard, county_list, county_create, county_update, county_delete

urlpatterns = [
    path("", dashboard, name="dashboard"),

    path("counties/", county_list, name="county_list"),
    path("counties/add/", county_create, name="county_add"),
    path("counties/<int:pk>/edit/", county_update, name="county_edit"),
    path("counties/<int:pk>/delete/", county_delete, name="county_delete"),
]
