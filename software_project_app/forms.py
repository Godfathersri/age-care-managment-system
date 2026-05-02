from django import forms    
from django.contrib.auth.hashers import make_password
from django.forms.widgets import DateInput
from .models import CustomUser, Prescription, EmergencyContact,StaffSchedule,ServiceTracking , Billing,InventoryItem,Staff
from .models import RoomAllocation
from django.core.exceptions import ValidationError
from django.core.validators import validate_email

# Optional: Add your manual ID check list here if needed
VALID_MANUAL_IDS = ['STAFF123', 'ADMIN001']

class CustomUserCreationForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(),
        label="Password"
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(),
        label="Confirm Password"
    )

    phone_number = forms.CharField(
        widget=forms.TextInput(attrs={
            'pattern': r'^04\d{8}$',
            'title': 'Enter a valid Australian phone number starting with 04 and 10 digits total (e.g., 0404987987)'
        }),
        label='Phone Number'
    )

    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'pattern': r'^[\w\.-]+@[\w\.-]+\.\w{2,4}$',
            'title': 'Enter a valid email format (e.g., user@example.com)'
        }),
        label='Email'
    )
    class Meta:
        model = CustomUser
        fields = [
            'first_name',
            'last_name',
            'email',
            'password',
            'confirm_password',
            'role',
            'date_of_birth',
            'phone_number',
            'id_number'
        ]
        widgets = {
            'date_of_birth': DateInput(attrs={'type': 'date'})
        }
    def clean_email(self):
        email = self.cleaned_data.get('email')
        try:
            validate_email(email)
        except ValidationError:
            raise forms.ValidationError("Enter a valid email format (e.g., user@example.com)")
        return email

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        id_number = cleaned_data.get('id_number')
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        
        if password and confirm_password and password != confirm_password:
            self.add_error("confirm_password", "Passwords do not match")

        # Require ID for staff/admin
        if role in ['Staff', 'Admin'] and not id_number:
            raise forms.ValidationError("Staff and Admin must enter a valid ID number.")

        # Optional: If you're using a manual ID validation list
        if role in ['Staff', 'Admin'] and id_number not in VALID_MANUAL_IDS:
            raise forms.ValidationError("The entered ID number is not valid.")

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.password = make_password(self.cleaned_data['password'])  # Hash password manually
        if commit:
            user.save()
        return user

# Form for admin to update Client information (add/edit client)
class ClientUpdateForm(forms.ModelForm):
    # Access room number from Client model
    room_number = forms.CharField(max_length=20, required=False, label='Room Number')

    class Meta:
        model = CustomUser
        fields = [
            'first_name',
            'last_name',
            'email',
            'date_of_birth',
            'phone_number',
        ]
        widgets = {
            'date_of_birth': DateInput(attrs={'type': 'date'})
        }

    def __init__(self, *args, **kwargs):
        # Get the client object separately
        self.client_instance = kwargs.pop('client_instance', None)
        super().__init__(*args, **kwargs)

        if self.client_instance:
            self.fields['room_number'].initial = self.client_instance.room_number

    def save(self, commit=True):
        user = super().save(commit)
        if self.client_instance:
            self.client_instance.room_number = self.cleaned_data.get('room_number')
            if commit:
                self.client_instance.save()
        return user


class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = ['client', 'medicine_name', 'dosage', 'instructions']


class RoomAllocationForm(forms.ModelForm):
    class Meta:
        model = RoomAllocation
        fields = ['room_number', 'Room_type', 'client', 'assigned_staff', 'status']
        
class StaffScheduleForm(forms.ModelForm):
    class Meta:
        model = StaffSchedule
        fields = ['staff', 'date', 'shift_type', 'start_time', 'end_time']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }

class EmergencyContactForm(forms.ModelForm):
    class Meta:
        model = EmergencyContact
        fields = ['name', 'phone', 'relation']

class ServiceTrackingForm(forms.ModelForm):
    class Meta:
        model = ServiceTracking
        fields = ['client', 'staff', 'service_type', 'status', 'date']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'})
        }


class billingForm(forms.ModelForm):
    class Meta:
        model = Billing
        fields = ['client' , 'date_issued' , 'service_discription' , 'amount' , 'status']
        widgets = {
            'date_issued' : forms.DateInput(attrs={'type' : 'date'}), 
        }
class InventoryForm(forms.ModelForm):
    class Meta:
        model = InventoryItem
        fields = ['item_name' , 'category' , 'quantity' , 'restock_level' , 'supplier']
class StaffForm(forms.ModelForm):
    class Meta:
        model = Staff
        fields = ['user', 'provider', 'staff_id', 'phone', 'staff_role']
