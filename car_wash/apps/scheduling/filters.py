from __future__ import annotations

import django_filters

from car_wash.apps.scheduling.models import Appointment


class AppointmentFilter(django_filters.FilterSet):
    start_time_gte = django_filters.IsoDateTimeFilter(field_name="start_time", lookup_expr="gte")
    start_time_lte = django_filters.IsoDateTimeFilter(field_name="start_time", lookup_expr="lte")
    end_time_gte = django_filters.IsoDateTimeFilter(field_name="end_time", lookup_expr="gte")
    end_time_lte = django_filters.IsoDateTimeFilter(field_name="end_time", lookup_expr="lte")

    class Meta:
        model = Appointment
        fields = ["status", "customer", "vehicle", "service"]
