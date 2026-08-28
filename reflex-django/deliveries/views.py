from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.views.generic import DetailView, ListView
from accounts.models import User
from .forms import AssignDeliveryForm, DeliveryCreateForm, ScanConfirmForm, StatusUpdateForm
from .models import Delivery
from .permissions import can_view_delivery, role_required
from .services import assign_delivery, confirm_scan, transition_delivery

class DashboardView(LoginRequiredMixin, View):
    template_name = 'dashboard.html'
    def get(self, request):
        qs = Delivery.objects.select_related('retailer','assigned_rider')
        if request.user.role == User.Role.RETAILER:
            qs = qs.filter(retailer=request.user)
        elif request.user.role == User.Role.RIDER:
            qs = qs.filter(assigned_rider=request.user)
        stats = {
            'total': qs.count(),
            'open': qs.exclude(status__in=[Delivery.Status.DELIVERED, Delivery.Status.CANCELLED]).count(),
            'delivered': qs.filter(status=Delivery.Status.DELIVERED).count(),
        }
        return render(request, self.template_name, {'deliveries': qs[:12], 'stats': stats})

class DeliveryListView(LoginRequiredMixin, ListView):
    model = Delivery
    template_name = 'deliveries/list.html'
    context_object_name = 'deliveries'
    paginate_by = 20
    def get_queryset(self):
        qs = Delivery.objects.select_related('retailer','assigned_rider')
        if self.request.user.role == User.Role.RETAILER:
            qs = qs.filter(retailer=self.request.user)
        elif self.request.user.role == User.Role.RIDER:
            qs = qs.filter(assigned_rider=self.request.user)
        q = self.request.GET.get('q')
        if q:
            qs = qs.filter(Q(customer_name__icontains=q) | Q(customer_phone__icontains=q) | Q(item_description__icontains=q))
        return qs.order_by('-created_at')

class DeliveryDetailView(LoginRequiredMixin, DetailView):
    model = Delivery
    template_name = 'deliveries/detail.html'
    context_object_name = 'delivery'
    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        if not can_view_delivery(self.request.user, obj): raise Http404
        return obj
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.role in [User.Role.DISPATCHER, User.Role.ADMIN]:
            context['assign_form'] = AssignDeliveryForm()
        return context

@role_required(User.Role.RETAILER, User.Role.ADMIN)
def delivery_create(request):
    if request.method == 'POST':
        form = DeliveryCreateForm(request.POST)
        if form.is_valid():
            delivery = form.save(commit=False)
            delivery.retailer = request.user
            delivery.save()
            messages.success(request, f'Delivery {delivery.public_id} created.')
            return redirect('delivery-detail', pk=delivery.pk)
    else: form = DeliveryCreateForm()
    return render(request, 'deliveries/form.html', {'form': form, 'title': 'Create Delivery Request'})

@role_required(User.Role.DISPATCHER, User.Role.ADMIN)
def delivery_assign(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)
    if request.method != 'POST': return redirect('delivery-detail', pk=pk)
    form = AssignDeliveryForm(request.POST)
    if form.is_valid():
        try:
            assign_delivery(delivery, form.cleaned_data['rider'], request.user)
            messages.success(request, 'Rider assigned successfully.')
        except ValidationError as e: messages.error(request, str(e))
    return redirect('delivery-detail', pk=pk)

@role_required(User.Role.RIDER, User.Role.DISPATCHER, User.Role.ADMIN)
def delivery_status(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)
    if request.user.role == User.Role.RIDER and delivery.assigned_rider_id != request.user.id: raise Http404
    if request.method == 'POST':
        form = StatusUpdateForm(delivery.status, request.POST)
        if form.is_valid():
            try:
                transition_delivery(delivery, form.cleaned_data['status'], request.user, form.cleaned_data['note'])
                messages.success(request, 'Delivery status updated.')
                return redirect('delivery-detail', pk=pk)
            except ValidationError as e: form.add_error('status', str(e))
    else: form = StatusUpdateForm(delivery.status)
    return render(request, 'deliveries/status_form.html', {'form': form, 'delivery': delivery})

@role_required(User.Role.RETAILER, User.Role.RIDER, User.Role.DISPATCHER, User.Role.ADMIN)
def scan_confirm(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)
    if not can_view_delivery(request.user, delivery): raise Http404
    if request.method == 'POST':
        form = ScanConfirmForm(request.POST)
        if form.is_valid():
            try:
                scan, created = confirm_scan(delivery, request.user, form.cleaned_data['scan_token'])
                messages.success(request, 'Delivery confirmation recorded.' if created else 'This confirmation was already recorded.')
                return redirect('delivery-detail', pk=pk)
            except ValidationError as e: form.add_error('scan_token', str(e))
    else: form = ScanConfirmForm()
    return render(request, 'deliveries/scan.html', {'form': form, 'delivery': delivery})
