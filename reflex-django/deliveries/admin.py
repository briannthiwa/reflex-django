from django.contrib import admin
from .models import Delivery, DeliveryStatusHistory, ScanConfirmation

class StatusHistoryInline(admin.TabularInline):
    model = DeliveryStatusHistory
    extra = 0
    readonly_fields = ('created_at',)

@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ('public_id','customer_name','retailer','assigned_rider','status','created_at','delivered_at')
    list_filter = ('status','created_at')
    search_fields = ('customer_name','customer_phone','item_description')
    autocomplete_fields = ('retailer','assigned_rider')
    readonly_fields = ('reference','created_at','updated_at','delivered_at')
    inlines = [StatusHistoryInline]

@admin.register(DeliveryStatusHistory)
class HistoryAdmin(admin.ModelAdmin):
    list_display = ('delivery','from_status','to_status','changed_by','created_at')
    list_filter = ('to_status',)

@admin.register(ScanConfirmation)
class ScanAdmin(admin.ModelAdmin):
    list_display = ('delivery','scan_token','scanned_by','confirmed','created_at')
    search_fields = ('scan_token',)
