from __future__ import annotations

from django.urls import path

from car_wash.apps.scheduling import views


urlpatterns = [
    path("appointments/", views.AppointmentListCreateView.as_view()),
    path("appointments/<str:appointment_id>/status/", views.AppointmentStatusUpdateView.as_view()),
    path("appointments/<str:appointment_id>/cancel/", views.AppointmentCancelView.as_view()),
]
