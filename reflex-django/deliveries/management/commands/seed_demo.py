from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from deliveries.models import Delivery

class Command(BaseCommand):
    help = 'Create demo users and delivery requests.'
    def handle(self, *args, **options):
        User = get_user_model()
        users = [
            ('retailer1', 'Jane', 'Retailer', 'RETAILER', 'retailerpass'),
            ('dispatcher1', 'Daniel', 'Dispatcher', 'DISPATCHER', 'dispatchpass'),
            ('rider1', 'Ruth', 'Rider', 'RIDER', 'riderpass'),
            ('rider2', 'Sam', 'Rider', 'RIDER', 'riderpass'),
        ]
        created_users = {}
        for username, first, last, role, password in users:
            user, _ = User.objects.get_or_create(username=username, defaults={'first_name':first,'last_name':last,'role':role})
            user.first_name, user.last_name, user.role = first, last, role
            user.set_password(password); user.save()
            created_users[role] = user
        retailer = created_users['RETAILER']
        for i, customer in enumerate([('Alice Wanjiku','0711000001'),('Kevin Mwangi','0711000002'),('Mercy Njeri','0711000003')], 1):
            Delivery.objects.get_or_create(retailer=retailer, customer_phone=customer[1], defaults={'customer_name':customer[0],'delivery_address':f'Nairobi route {i}','item_description':f'Demo order {i}'})
        self.stdout.write(self.style.SUCCESS('Demo data ready. Users: retailer1, dispatcher1, rider1, rider2.'))
