from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from accounts.models import User
from .models import Delivery, DeliveryStatusHistory
from .permissions import can_view_delivery
from .services import assign_delivery, confirm_scan, transition_delivery

class DeliverySerializer(serializers.ModelSerializer):
    retailer_name = serializers.CharField(source='retailer.get_full_name', read_only=True)
    rider_name = serializers.CharField(source='assigned_rider.get_full_name', read_only=True)
    class Meta:
        model = Delivery
        fields = ['id','reference','public_id','retailer','retailer_name','customer_name','customer_phone','delivery_address','item_description','assigned_rider','rider_name','status','delivery_note','created_at','updated_at','delivered_at']
        read_only_fields = ['reference','public_id','retailer','status','created_at','updated_at','delivered_at']

class StatusHistorySerializer(serializers.ModelSerializer):
    changed_by_name = serializers.CharField(source='changed_by.get_full_name', read_only=True)
    class Meta:
        model = DeliveryStatusHistory
        fields = ['id','from_status','to_status','changed_by','changed_by_name','note','created_at']

class DeliveryViewSet(viewsets.ModelViewSet):
    queryset = Delivery.objects.select_related('retailer','assigned_rider').all()
    serializer_class = DeliverySerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        qs = super().get_queryset()
        u = self.request.user
        if u.role == User.Role.RETAILER: qs = qs.filter(retailer=u)
        elif u.role == User.Role.RIDER: qs = qs.filter(assigned_rider=u)
        return qs
    def perform_create(self, serializer):
        if self.request.user.role not in [User.Role.RETAILER, User.Role.ADMIN]:
            raise serializers.ValidationError({'detail':'Only retailer staff or administrators can create deliveries.'})
        serializer.save(retailer=self.request.user)
    def retrieve(self, request, *args, **kwargs):
        obj = self.get_object()
        if not can_view_delivery(request.user, obj): return Response({'detail':'Not found.'}, status=404)
        return super().retrieve(request, *args, **kwargs)
    @action(detail=True, methods=['post'])
    def assign(self, request, pk=None):
        delivery = self.get_object()
        if request.user.role not in [User.Role.DISPATCHER, User.Role.ADMIN]: return Response({'detail':'Forbidden.'}, status=403)
        rider = User.objects.filter(pk=request.data.get('rider_id'), role=User.Role.RIDER, is_active=True).first()
        if not rider: return Response({'detail':'Valid rider is required.'}, status=400)
        try: obj = assign_delivery(delivery, rider, request.user)
        except DjangoValidationError as e: return Response({'detail':str(e)}, status=400)
        return Response(DeliverySerializer(obj).data)
    @action(detail=True, methods=['post'])
    def transition(self, request, pk=None):
        delivery = self.get_object()
        allowed = request.data.get('status')
        if request.user.role == User.Role.RIDER and delivery.assigned_rider_id != request.user.id: return Response({'detail':'Forbidden.'}, status=403)
        try: obj = transition_delivery(delivery, allowed, request.user, request.data.get('note',''))
        except DjangoValidationError as e: return Response({'detail':str(e)}, status=400)
        return Response(DeliverySerializer(obj).data)
    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        delivery = self.get_object()
        return Response(StatusHistorySerializer(delivery.history.select_related('changed_by'), many=True).data)
    @action(detail=True, methods=['post'])
    def scan_confirm(self, request, pk=None):
        delivery = self.get_object()
        token = request.data.get('scan_token')
        if not token: return Response({'detail':'scan_token is required.'}, status=400)
        try: scan, created = confirm_scan(delivery, request.user, token)
        except DjangoValidationError as e: return Response({'detail':str(e)}, status=400)
        return Response({'confirmed': scan.confirmed, 'created': created, 'scan_token': scan.scan_token})
