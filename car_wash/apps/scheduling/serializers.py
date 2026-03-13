from __future__ import annotations

from rest_framework import serializers

from car_wash.apps.scheduling.models import Appointment


class AppointmentCreateSerializer(serializers.Serializer):
    customer_id = serializers.UUIDField()
    vehicle_id = serializers.UUIDField()
    service_id = serializers.UUIDField()
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField()


class AppointmentSerializer(serializers.ModelSerializer[Appointment]):
    class Meta:
        model = Appointment
        fields = [
            "id",
            "customer",
            "vehicle",
            "service",
            "start_time",
            "end_time",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class AppointmentStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=["in_progress", "done"])
