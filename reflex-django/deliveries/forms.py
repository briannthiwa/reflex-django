from django import forms
from .models import Delivery

class DeliveryCreateForm(forms.ModelForm):
    class Meta:
        model = Delivery
        fields = ('customer_name','customer_phone','delivery_address','item_description')
        widgets = {'delivery_address': forms.Textarea(attrs={'rows': 3}), 'item_description': forms.Textarea(attrs={'rows': 3})}

class AssignDeliveryForm(forms.Form):
    rider = forms.ModelChoiceField(queryset=None)
    def __init__(self, *args, **kwargs):
        from accounts.models import User
        super().__init__(*args, **kwargs)
        self.fields['rider'].queryset = User.objects.filter(role=User.Role.RIDER, is_active=True)

class StatusUpdateForm(forms.Form):
    status = forms.ChoiceField(choices=[])
    note = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 3}))
    def __init__(self, current_status, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .services import ALLOWED_TRANSITIONS
        self.fields['status'].choices = [(s, Delivery.Status(s).label) for s in ALLOWED_TRANSITIONS.get(current_status, set())]

class ScanConfirmForm(forms.Form):
    scan_token = forms.CharField(max_length=100, label='Delivery QR / confirmation token')
