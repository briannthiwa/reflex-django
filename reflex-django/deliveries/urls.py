from django.urls import path
from .views import DeliveryDetailView, DeliveryListView, delivery_assign, delivery_create, delivery_status, scan_confirm
urlpatterns = [
    path('', DeliveryListView.as_view(), name='delivery-list'),
    path('new/', delivery_create, name='delivery-create'),
    path('<int:pk>/', DeliveryDetailView.as_view(), name='delivery-detail'),
    path('<int:pk>/assign/', delivery_assign, name='delivery-assign'),
    path('<int:pk>/status/', delivery_status, name='delivery-status'),
    path('<int:pk>/scan/', scan_confirm, name='scan-confirm'),
]
