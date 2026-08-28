import uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

class Delivery(models.Model):
    class Status(models.TextChoices):
        CREATED = 'CREATED', 'Created'
        ASSIGNED = 'ASSIGNED', 'Assigned'
        PICKED_UP = 'PICKED_UP', 'Picked Up'
        DELIVERED = 'DELIVERED', 'Delivered'
        CANCELLED = 'CANCELLED', 'Cancelled'

    reference = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    retailer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='retailer_deliveries')
    customer_name = models.CharField(max_length=150)
    customer_phone = models.CharField(max_length=30)
    delivery_address = models.TextField()
    item_description = models.TextField()
    assigned_rider = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='assigned_deliveries')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.CREATED)
    proof_of_delivery = models.ImageField(upload_to='proofs/%Y/%m/', blank=True, null=True)
    delivery_note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    delivered_at = models.DateTimeField(blank=True, null=True)

    def clean(self):
        if self.assigned_rider and getattr(self.assigned_rider, 'role', None) != 'RIDER':
            raise ValidationError({'assigned_rider': 'Assigned user must have the Rider role.'})
        if self.status == self.Status.ASSIGNED and not self.assigned_rider:
            raise ValidationError({'assigned_rider': 'Assigned deliveries must have a rider.'})

    @property
    def public_id(self):
        return str(self.reference).split('-')[0].upper()

    def __str__(self):
        return f'{self.public_id} — {self.customer_name}'

class DeliveryStatusHistory(models.Model):
    delivery = models.ForeignKey(Delivery, on_delete=models.CASCADE, related_name='history')
    from_status = models.CharField(max_length=20, blank=True)
    to_status = models.CharField(max_length=20, choices=Delivery.Status.choices)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='status_changes')
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

class ScanConfirmation(models.Model):
    delivery = models.ForeignKey(Delivery, on_delete=models.CASCADE, related_name='scans')
    scanned_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='delivery_scans')
    scan_token = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    confirmed = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']
