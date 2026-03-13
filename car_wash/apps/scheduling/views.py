from __future__ import annotations

from typing import Any
from uuid import UUID

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import ListCreateAPIView

from car_wash.apps.scheduling.filters import AppointmentFilter
from car_wash.apps.scheduling.models import Appointment
from car_wash.apps.scheduling.serializers import (
    AppointmentCreateSerializer,
    AppointmentSerializer,
    AppointmentStatusSerializer,
)
from car_wash.apps.scheduling.services import AppointmentService, SchedulingError


class AppointmentListCreateView(ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = AppointmentSerializer
    queryset = (
        Appointment.objects.select_related("customer", "vehicle", "service", "service__wash_bay")
        .order_by("start_time")
    )
    filter_backends = [DjangoFilterBackend]
    filterset_class = AppointmentFilter

    def create(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        in_serializer = AppointmentCreateSerializer(data=request.data)
        in_serializer.is_valid(raise_exception=True)
        data = in_serializer.validated_data

        try:
            appointment = AppointmentService.create_appointment(
                customer_id=data["customer_id"],
                vehicle_id=data["vehicle_id"],
                service_id=data["service_id"],
                start_time=data["start_time"],
                end_time=data["end_time"],
            )
        except SchedulingError as exc:
            return Response({"detail": exc.message, "code": exc.code}, status=status.HTTP_400_BAD_REQUEST)

        return Response(AppointmentSerializer(appointment).data, status=status.HTTP_201_CREATED)


class AppointmentStatusUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request: Request, appointment_id: str, *args: Any, **kwargs: Any) -> Response:
        serializer = AppointmentStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        to_status = str(serializer.validated_data["status"])

        try:
            updated = AppointmentService.transition_status(
                appointment_id=UUID(appointment_id), to_status=to_status
            )
        except SchedulingError as exc:
            return Response({"detail": exc.message, "code": exc.code}, status=status.HTTP_400_BAD_REQUEST)

        return Response(AppointmentSerializer(updated).data, status=status.HTTP_200_OK)


class AppointmentCancelView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request: Request, appointment_id: str, *args: Any, **kwargs: Any) -> Response:
        try:
            cancelled = AppointmentService.cancel_appointment(appointment_id=UUID(appointment_id))
        except SchedulingError as exc:
            return Response({"detail": exc.message, "code": exc.code}, status=status.HTTP_400_BAD_REQUEST)
        return Response(AppointmentSerializer(cancelled).data, status=status.HTTP_200_OK)
