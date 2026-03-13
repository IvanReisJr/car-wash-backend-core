from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from car_wash.config import USER_TYPES
from car_wash.apps.fleet.models import Vehicle
from car_wash.apps.inventory.models import AppointmentMaterial, Product
from car_wash.apps.inventory.services import confirm_and_deduct_stock
from car_wash.apps.scheduling.models import AppointmentStatus, Service, WashBay
from car_wash.apps.scheduling.services import AppointmentService, SchedulingError, calculate_service_cost
from car_wash.apps.vendor.models import Vendor


class AppointmentServiceTests(TestCase):
    def setUp(self) -> None:
        user_model = get_user_model()
        self.customer = user_model.objects.create_user(
            email="customer@example.com",
            password="pass",
            phone="111",
            user_type=USER_TYPES["CUSTOMER"],
        )
        self.vendor_user = user_model.objects.create_user(
            email="vendor@example.com",
            password="pass",
            phone="222",
            user_type=USER_TYPES["VENDOR"],
        )
        self.vendor = Vendor.objects.create(uid=self.vendor_user, company_name="V1")
        self.wash_bay = WashBay.objects.create(vendor=self.vendor, name="Bay 1")
        self.service = Service.objects.create(vendor=self.vendor, wash_bay=self.wash_bay, name="Wash")
        self.other_service = Service.objects.create(vendor=self.vendor, wash_bay=self.wash_bay, name="Polish")
        self.vehicle = Vehicle.objects.create(plate="AAA0A00", brand="X", model="Y", year=2020, color="Black")

    def test_booking_detects_conflict(self) -> None:
        start = timezone.now() + timedelta(hours=1)
        end = start + timedelta(hours=1)
        AppointmentService.create_appointment(
            customer_id=self.customer.id,
            vehicle_id=self.vehicle.id,
            service_id=self.service.id,
            start_time=start,
            end_time=end,
        )
        with self.assertRaises(SchedulingError):
            AppointmentService.create_appointment(
                customer_id=self.customer.id,
                vehicle_id=self.vehicle.id,
                service_id=self.other_service.id,
                start_time=start + timedelta(minutes=30),
                end_time=end + timedelta(minutes=30),
            )

    def test_status_transitions(self) -> None:
        start = timezone.now() + timedelta(hours=3)
        end = start + timedelta(hours=1)
        appt = AppointmentService.create_appointment(
            customer_id=self.customer.id,
            vehicle_id=self.vehicle.id,
            service_id=self.service.id,
            start_time=start,
            end_time=end,
        )
        self.assertEqual(appt.status, AppointmentStatus.PENDING)
        appt = AppointmentService.transition_status(appointment_id=appt.id, to_status=AppointmentStatus.IN_PROGRESS)
        self.assertEqual(appt.status, AppointmentStatus.IN_PROGRESS)
        appt = AppointmentService.transition_status(appointment_id=appt.id, to_status=AppointmentStatus.DONE)
        self.assertEqual(appt.status, AppointmentStatus.DONE)
        with self.assertRaises(SchedulingError):
            AppointmentService.transition_status(appointment_id=appt.id, to_status=AppointmentStatus.IN_PROGRESS)

    def test_cancel_free_threshold(self) -> None:
        start = timezone.now() + timedelta(hours=3)
        end = start + timedelta(hours=1)
        appt = AppointmentService.create_appointment(
            customer_id=self.customer.id,
            vehicle_id=self.vehicle.id,
            service_id=self.service.id,
            start_time=start,
            end_time=end,
        )
        appt = AppointmentService.cancel_appointment(appointment_id=appt.id)
        self.assertEqual(appt.status, AppointmentStatus.CANCELLED_FREE)

    def test_cancel_penalty_within_threshold(self) -> None:
        start = timezone.now() + timedelta(hours=1, minutes=30)
        end = start + timedelta(hours=1)
        appt = AppointmentService.create_appointment(
            customer_id=self.customer.id,
            vehicle_id=self.vehicle.id,
            service_id=self.service.id,
            start_time=start,
            end_time=end,
        )
        appt = AppointmentService.cancel_appointment(appointment_id=appt.id)
        self.assertEqual(appt.status, AppointmentStatus.CANCELLED_PENALTY)

    def test_calculate_service_cost(self) -> None:
        start = timezone.now() + timedelta(hours=3)
        end = start + timedelta(hours=1)
        appt = AppointmentService.create_appointment(
            customer_id=self.customer.id,
            vehicle_id=self.vehicle.id,
            service_id=self.service.id,
            start_time=start,
            end_time=end,
        )
        shampoo = Product.objects.create(
            name="Shampoo",
            sku="SKU-SHAMPOO",
            unit_measure="ml",
            current_stock="10.00",
            cost_per_unit="2.50",
        )
        wax = Product.objects.create(
            name="Wax",
            sku="SKU-WAX",
            unit_measure="ml",
            current_stock="10.00",
            cost_per_unit="10.00",
        )
        AppointmentMaterial.objects.create(
            appointment=appt,
            product=shampoo,
            quantity_used=Decimal("3.00"),
            unit_cost_at_time=shampoo.cost_per_unit,
        )
        AppointmentMaterial.objects.create(
            appointment=appt,
            product=wax,
            quantity_used=Decimal("0.50"),
            unit_cost_at_time=wax.cost_per_unit,
        )

        self.assertEqual(calculate_service_cost(appointment_id=appt.id), Decimal("12.50"))

    def test_confirm_and_deduct_stock_subtracts_stock(self) -> None:
        start = timezone.now() + timedelta(hours=3)
        end = start + timedelta(hours=1)
        appt = AppointmentService.create_appointment(
            customer_id=self.customer.id,
            vehicle_id=self.vehicle.id,
            service_id=self.service.id,
            start_time=start,
            end_time=end,
        )
        product = Product.objects.create(
            name="Soap",
            sku="SKU-SOAP",
            unit_measure="ml",
            current_stock="5.00",
            cost_per_unit="1.00",
        )
        AppointmentMaterial.objects.create(
            appointment=appt,
            product=product,
            quantity_used=Decimal("2.00"),
            unit_cost_at_time=product.cost_per_unit,
        )
        confirm_and_deduct_stock(appointment_id=appt.id)
        product.refresh_from_db()
        self.assertEqual(product.current_stock, Decimal("3"))

    def test_confirm_and_deduct_stock_validates_insufficient_stock(self) -> None:
        start = timezone.now() + timedelta(hours=3)
        end = start + timedelta(hours=1)
        appt = AppointmentService.create_appointment(
            customer_id=self.customer.id,
            vehicle_id=self.vehicle.id,
            service_id=self.service.id,
            start_time=start,
            end_time=end,
        )
        product = Product.objects.create(
            name="Soap",
            sku="SKU-SOAP-2",
            unit_measure="ml",
            current_stock="1.00",
            cost_per_unit="1.00",
        )
        AppointmentMaterial.objects.create(
            appointment=appt,
            product=product,
            quantity_used=Decimal("2.00"),
            unit_cost_at_time=product.cost_per_unit,
        )
        with self.assertRaises(ValidationError):
            confirm_and_deduct_stock(appointment_id=appt.id)
