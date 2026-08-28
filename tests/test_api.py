from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from deliveries.models import Delivery

class DeliveryAPITests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username='ret', password='pass', role='RETAILER', first_name='Retailer')
        self.dispatcher = User.objects.create_user(username='disp', password='pass', role='DISPATCHER')
        self.rider = User.objects.create_user(username='rider', password='pass', role='RIDER')
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def test_create_delivery(self):
        r = self.client.post('/api/deliveries/', {'customer_name':'Alice','customer_phone':'0712','delivery_address':'Nairobi','item_description':'Medicine'}, format='json')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Delivery.objects.count(), 1)

    def test_retailer_cannot_assign(self):
        d = Delivery.objects.create(retailer=self.user, customer_name='Alice', customer_phone='0712', delivery_address='Nairobi', item_description='Medicine')
        r = self.client.post(f'/api/deliveries/{d.pk}/assign/', {'rider_id': self.rider.pk}, format='json')
        self.assertEqual(r.status_code, 403)
