from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from deliveries.models import Delivery, DeliveryStatusHistory
from deliveries.services import assign_delivery, confirm_scan, transition_delivery

class ReflexServiceTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.retailer = User.objects.create_user(username='ret', password='x', role='RETAILER')
        self.dispatcher = User.objects.create_user(username='disp', password='x', role='DISPATCHER')
        self.rider = User.objects.create_user(username='rider', password='x', role='RIDER')
        self.other = User.objects.create_user(username='other', password='x', role='RIDER')
        self.delivery = Delivery.objects.create(retailer=self.retailer, customer_name='Test Customer', customer_phone='0700', delivery_address='Nairobi', item_description='Laptop')

    def test_assign_and_status_flow(self):
        assign_delivery(self.delivery, self.rider, self.dispatcher)
        self.delivery.refresh_from_db()
        self.assertEqual(self.delivery.status, Delivery.Status.ASSIGNED)
        transition_delivery(self.delivery, Delivery.Status.PICKED_UP, self.rider)
        transition_delivery(self.delivery, Delivery.Status.DELIVERED, self.rider)
        self.delivery.refresh_from_db()
        self.assertEqual(self.delivery.status, Delivery.Status.DELIVERED)
        self.assertEqual(DeliveryStatusHistory.objects.filter(delivery=self.delivery).count(), 3)

    def test_invalid_transition_rejected(self):
        with self.assertRaises(ValidationError):
            transition_delivery(self.delivery, Delivery.Status.DELIVERED, self.dispatcher)

    def test_duplicate_scan_token_is_idempotent(self):
        assign_delivery(self.delivery, self.rider, self.dispatcher)
        transition_delivery(self.delivery, Delivery.Status.PICKED_UP, self.rider)
        transition_delivery(self.delivery, Delivery.Status.DELIVERED, self.rider)
        first, created = confirm_scan(self.delivery, self.rider, 'QR-123')
        second, created2 = confirm_scan(self.delivery, self.rider, 'QR-123')
        self.assertTrue(first.confirmed)
        self.assertTrue(created)
        self.assertFalse(created2)
        self.assertEqual(first.pk, second.pk)
