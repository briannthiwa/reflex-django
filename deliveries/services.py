from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from .models import Delivery, DeliveryStatusHistory, ScanConfirmation

ALLOWED_TRANSITIONS = {
    Delivery.Status.CREATED: {Delivery.Status.ASSIGNED, Delivery.Status.CANCELLED},
    Delivery.Status.ASSIGNED: {Delivery.Status.PICKED_UP, Delivery.Status.CANCELLED},
    Delivery.Status.PICKED_UP: {Delivery.Status.DELIVERED},
    Delivery.Status.DELIVERED: set(),
    Delivery.Status.CANCELLED: set(),
}

@transaction.atomic
def assign_delivery(delivery, rider, actor):
    delivery = Delivery.objects.select_for_update().get(pk=delivery.pk)
    if delivery.status != Delivery.Status.CREATED:
        raise ValidationError('Only CREATED deliveries can be assigned.')
    if getattr(rider, 'role', None) != 'RIDER':
        raise ValidationError('Selected user is not a rider.')
    delivery.assigned_rider = rider
    delivery.save(update_fields=['assigned_rider'])
    return transition_delivery(delivery, Delivery.Status.ASSIGNED, actor, 'Rider assigned.')

@transaction.atomic
def transition_delivery(delivery, new_status, actor, note=''):
    delivery = Delivery.objects.select_for_update().get(pk=delivery.pk)
    old_status = delivery.status
    if new_status not in ALLOWED_TRANSITIONS.get(old_status, set()):
        raise ValidationError(f'Invalid status transition: {old_status} -> {new_status}.')
    if new_status == Delivery.Status.DELIVERED:
        delivery.delivered_at = timezone.now()
    delivery.status = new_status
    delivery.full_clean()
    delivery.save()
    DeliveryStatusHistory.objects.create(
        delivery=delivery, from_status=old_status, to_status=new_status,
        changed_by=actor, note=note,
    )
    return delivery

@transaction.atomic
def confirm_scan(delivery, actor, scan_token):
    delivery = Delivery.objects.select_for_update().get(pk=delivery.pk)
    scan, created = ScanConfirmation.objects.get_or_create(
        scan_token=scan_token,
        defaults={'delivery': delivery, 'scanned_by': actor, 'confirmed': False},
    )
    if scan.delivery_id != delivery.id:
        raise ValidationError('Scan token belongs to another delivery.')
    if delivery.status != Delivery.Status.DELIVERED:
        raise ValidationError('Order confirmation scanning is only valid after delivery.')
    if not scan.confirmed:
        scan.confirmed = True
        scan.scanned_by = actor
        scan.save(update_fields=['confirmed','scanned_by'])
    return scan, created
