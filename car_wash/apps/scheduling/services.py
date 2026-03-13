from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from uuid import UUID

from django.db import transaction
from django.db.models import DecimalField, F, Q, Sum, Value
from django.db.models.functions import Coalesce
from django.utils import timezone

from car_wash.apps.authentication.models import CustomUser
from car_wash.apps.fleet.models import Vehicle
from car_wash.apps.scheduling.models import (
    Appointment,
    AppointmentStatus,
    Service,
    WashBay,
)


@dataclass(frozen=True, slots=True)
class SchedulingError(Exception):
    code: str
    message: str

    def __str__(self) -> str:
        return f"{self.code}: {self.message}"


class AppointmentService:
    @staticmethod
    def create_appointment(
        *,
        customer_id: UUID,
        vehicle_id: UUID,
        service_id: UUID,
        start_time: datetime,
        end_time: datetime,
    ) -> Appointment:
        if timezone.is_naive(start_time) or timezone.is_naive(end_time):
            raise SchedulingError(code="invalid_datetime", message="Timezone-aware datetimes required")
        if start_time >= end_time:
            raise SchedulingError(code="invalid_range", message="start_time must be before end_time")

        try:
            customer = CustomUser.objects.get(id=customer_id)
        except CustomUser.DoesNotExist as exc:
            raise SchedulingError(code="customer_not_found", message="Customer not found") from exc
        try:
            vehicle = Vehicle.objects.get(id=vehicle_id)
        except Vehicle.DoesNotExist as exc:
            raise SchedulingError(code="vehicle_not_found", message="Vehicle not found") from exc
        try:
            service = Service.objects.select_related("wash_bay", "vendor").get(id=service_id)
        except Service.DoesNotExist as exc:
            raise SchedulingError(code="service_not_found", message="Service not found") from exc

        if not service.is_active:
            raise SchedulingError(code="inactive_service", message="Service is inactive")

        with transaction.atomic():
            try:
                wash_bay = (
                    WashBay.objects.select_for_update()
                    .select_related("vendor")
                    .get(id=service.wash_bay_id)
                )
            except WashBay.DoesNotExist as exc:
                raise SchedulingError(code="wash_bay_not_found", message="Wash bay not found") from exc
            if not wash_bay.is_active:
                raise SchedulingError(code="inactive_wash_bay", message="Wash bay is inactive")

            if AppointmentService._has_conflict(
                wash_bay_id=wash_bay.id, start_time=start_time, end_time=end_time
            ):
                raise SchedulingError(code="time_conflict", message="Conflicting appointment exists")

            return Appointment.objects.create(
                customer=customer,
                vehicle=vehicle,
                service=service,
                start_time=start_time,
                end_time=end_time,
                status=AppointmentStatus.PENDING,
            )

    @staticmethod
    def cancel_appointment(*, appointment_id: UUID) -> Appointment:
        threshold = timedelta(hours=2)
        with transaction.atomic():
            try:
                appointment = Appointment.objects.select_for_update().get(id=appointment_id)
            except Appointment.DoesNotExist as exc:
                raise SchedulingError(code="appointment_not_found", message="Appointment not found") from exc
            if appointment.status in {AppointmentStatus.DONE}:
                raise SchedulingError(code="cannot_cancel", message="Appointment already done")
            if appointment.status in {
                AppointmentStatus.CANCELLED_FREE,
                AppointmentStatus.CANCELLED_PENALTY,
            }:
                return appointment

            now = timezone.now()
            delta = appointment.start_time - now
            appointment.status = (
                AppointmentStatus.CANCELLED_FREE
                if delta >= threshold
                else AppointmentStatus.CANCELLED_PENALTY
            )
            appointment.save(update_fields=["status", "updated_at"])
            return appointment

    @staticmethod
    def transition_status(*, appointment_id: UUID, to_status: str) -> Appointment:
        if to_status not in AppointmentStatus.values:
            raise SchedulingError(code="invalid_status", message="Unknown status")

        allowed: dict[str, set[str]] = {
            AppointmentStatus.PENDING: {AppointmentStatus.IN_PROGRESS},
            AppointmentStatus.IN_PROGRESS: {AppointmentStatus.DONE},
            AppointmentStatus.DONE: set(),
            AppointmentStatus.CANCELLED_FREE: set(),
            AppointmentStatus.CANCELLED_PENALTY: set(),
        }

        with transaction.atomic():
            try:
                appointment = Appointment.objects.select_for_update().get(id=appointment_id)
            except Appointment.DoesNotExist as exc:
                raise SchedulingError(code="appointment_not_found", message="Appointment not found") from exc
            current = appointment.status
            if to_status == current:
                return appointment
            if to_status not in allowed.get(current, set()):
                raise SchedulingError(code="invalid_transition", message=f"{current} -> {to_status} not allowed")

            appointment.status = to_status
            appointment.save(update_fields=["status", "updated_at"])
            return appointment

    @staticmethod
    def _has_conflict(*, wash_bay_id: UUID, start_time: datetime, end_time: datetime) -> bool:
        overlapping = Q(start_time__lt=end_time) & Q(end_time__gt=start_time)
        reserved_status = [AppointmentStatus.PENDING, AppointmentStatus.IN_PROGRESS]
        return (
            Appointment.objects.filter(service__wash_bay_id=wash_bay_id, status__in=reserved_status)
            .filter(overlapping)
            .exists()
        )


def calculate_service_cost(*, appointment_id: UUID) -> Decimal:
    from car_wash.apps.inventory.models import AppointmentMaterial

    output_field = DecimalField(max_digits=18, decimal_places=2)
    total = AppointmentMaterial.objects.filter(appointment_id=appointment_id).aggregate(
        total=Coalesce(
            Sum(F("quantity_used") * F("unit_cost_at_time"), output_field=output_field),
            Value(Decimal("0.00"), output_field=output_field),
        )
    )["total"]
    if total is None:
        return Decimal("0.00")
    return total
