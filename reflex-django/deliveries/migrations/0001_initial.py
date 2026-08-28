from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import uuid


class Migration(migrations.Migration):
    initial = True
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Delivery",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("reference", models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
                ("customer_name", models.CharField(max_length=150)),
                ("customer_phone", models.CharField(max_length=30)),
                ("delivery_address", models.TextField()),
                ("item_description", models.TextField()),
                ("status", models.CharField(choices=[("CREATED", "Created"), ("ASSIGNED", "Assigned"), ("PICKED_UP", "Picked Up"), ("DELIVERED", "Delivered"), ("CANCELLED", "Cancelled")], default="CREATED", max_length=20)),
                ("proof_of_delivery", models.ImageField(blank=True, null=True, upload_to="proofs/%Y/%m/")),
                ("delivery_note", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("delivered_at", models.DateTimeField(blank=True, null=True)),
                ("assigned_rider", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="assigned_deliveries", to=settings.AUTH_USER_MODEL)),
                ("retailer", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="retailer_deliveries", to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name="DeliveryStatusHistory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("from_status", models.CharField(blank=True, max_length=20)),
                ("to_status", models.CharField(choices=[("CREATED", "Created"), ("ASSIGNED", "Assigned"), ("PICKED_UP", "Picked Up"), ("DELIVERED", "Delivered"), ("CANCELLED", "Cancelled")], max_length=20)),
                ("note", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("changed_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="status_changes", to=settings.AUTH_USER_MODEL)),
                ("delivery", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="history", to="deliveries.delivery")),
            ],
            options={"ordering": ["created_at"]},
        ),
        migrations.CreateModel(
            name="ScanConfirmation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("scan_token", models.CharField(max_length=100, unique=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("confirmed", models.BooleanField(default=False)),
                ("delivery", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="scans", to="deliveries.delivery")),
                ("scanned_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="delivery_scans", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
