from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.shortcuts import render, redirect
from .forms import CustomUserCreationForm, ClientUpdateForm, RoomAllocationForm, EmergencyContactForm, StaffScheduleForm, ServiceTrackingForm , billingForm,InventoryForm,StaffForm
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from .models import Client, CustomUser, AgedCareProvider, Prescription, RoomAllocation, EmergencyContact, StaffSchedule, Staff, Billing, ServiceTracking,InventoryItem,CareLog
from django.contrib.auth.hashers import make_password
from .models import AgedCareProvider


def index(request):
    return render(request, 'index.html')

def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return render(request, 'login.html',{'message':'Account created successfully!'})
        else:
            #show form errors
            return render(request,'signup.html',{'form': form,'error':'Invalid data. Please fix the issues below.'})
    else:
        form = CustomUserCreationForm()
    return render(request, 'signup.html', {'form': form})

def login(request):
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']
        user = authenticate(request, email=email, password=password)
        if user:
            auth_login(request, user)
            if user.role == 'Admin':
                return admin_dashboard(request)
            elif user.role == 'Staff':
                return staff(request)
            else:
                return client(request)
        else:
            return render(request, 'login.html', {'error': 'Invalid email or password'})
    return render(request, 'login.html')
# Staff dashboard
@login_required(login_url='/login/')
def staff(request):
    if request.user.role != 'Staff':
        messages.error(request, "Access denied. Staff only.")
        return redirect('login')
    return render(request, 'staff.html')
# Client dashboard
@login_required(login_url='/login/')
def client(request):
    if request.user.role != 'Client':
        messages.error(request, "Access denied. Clients only.")
        return redirect('login')
    return render(request, 'client.html')
# Admin dashboard
@login_required(login_url='/login/')
def admin_dashboard(request):
    if request.user.role != 'Admin':
        messages.error(request, "Access denied. Admins only.")
        return redirect('login')
    return render(request, 'admin.html')
def logout_view(request):
    logout(request)
    return redirect('login')
def prescription(request):
    if request.user.role != 'Client':
        return render(request, 'unauthorized.html')  # Optional: a nice "Access Denied" page

    prescriptions = Prescription.objects.filter(client__user=request.user).order_by('-date_issued')
    return render(request, 'prescription.html', {'prescriptions': prescriptions})
   
def reports(request):
    return render(request,'reports.html')
def careprovider(request):
    return render(request,'careprovider.html')
def updatedetails(request):
    return render(request,'updatedetails.html')
def upc_appointment(request):
    return render(request,'upc_appointment.html')
def req_appointment(request):
    return render(request,'req_appointment.html')

def emergency_contacts(request):
    return render(request,'emergency_contacts.html')


# Resident management (Admin only)
@login_required(login_url='/login/')
def resident_management(request):
    if request.user.role != 'Admin':
        messages.error(request, "Access denied. Admins only.")
        return redirect('login')
    clients = Client.objects.select_related('user').all()
    return render(request, 'resident_management.html', {'clients': clients})

@login_required(login_url='/login/')
def add_client(request):
    if request.user.role != 'Admin':
        messages.error(request, "Access denied.")
        return redirect('login')

    if request.method == 'POST':
        form = ClientUpdateForm(request.POST)
        if form.is_valid():
            # Create a new user
            new_user = CustomUser.objects.create(
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                email=form.cleaned_data['email'],
                date_of_birth=form.cleaned_data['date_of_birth'],
                phone_number=form.cleaned_data['phone_number'],
                role='Client',
                password=make_password('client123')  # Auto set password
            )

               # Update room_number for Client
            client_profile = new_user.client  # Because post_save signal auto-created Client
            client_profile.room_number = form.cleaned_data['room_number']
            client_profile.save()
            
            return redirect('resident_management')
    else:
        form = ClientUpdateForm()

    return render(request, 'add_client.html', {'form': form})

# Edit client info
@login_required(login_url='/login/')
def edit_client(request, client_id):
    if request.user.role != 'Admin':
        messages.error(request, "Access denied.")
        return redirect('login')

    client = get_object_or_404(Client, id=client_id)
    form = ClientUpdateForm(instance=client.user)

    if request.method == 'POST':
        form = ClientUpdateForm(request.POST, instance=client.user)
        if form.is_valid():
            form.save()
            # Update room number
            client.room_number = form.cleaned_data['room_number']
            client.save()
            return redirect('resident_management')

    return render(request, 'edit_client.html', {'form': form, 'client': client})

# Delete client
@login_required(login_url='/login/')
def delete_client(request, client_id):
    if request.user.role != 'Admin':
        messages.error(request, "Access denied.")
        return redirect('login')

    client = get_object_or_404(Client, id=client_id)
    client.user.delete()  # Delete user first
    client.delete()
    return redirect('resident_management')

# View client details
@login_required(login_url='/login/')
def view_client(request, client_id):
    if request.user.role != 'Admin':
        messages.error(request, "Access denied.")
        return redirect('login')

    client = get_object_or_404(Client, id=client_id)
    return render(request, 'view_client.html', {'client': client})

from django.http import JsonResponse
from .models import Prescription  # assuming this model exists and has a ForeignKey to Client
from .forms import PrescriptionForm

@login_required(login_url='/login/')
def get_prescriptions(request):
    if request.user.role != 'Client':
        return JsonResponse({'error': 'Access denied'}, status=403)
    
    prescriptions = Prescription.objects.filter(client__user=request.user).values(
        'id', 'medicine_name', 'dosage', 'instructions', 'date_issued'
    )
    return JsonResponse(list(prescriptions), safe=False)
@login_required(login_url='/login/')
def add_prescription(request):
    if request.user.role != 'Staff':
        
        return redirect('login')

    if request.method == 'POST':
        form = PrescriptionForm(request.POST)
        if form.is_valid():
            prescription = form.save(commit=False)
            prescription.prescribed_by = request.user.staff
            prescription.save()
            messages.success(request, 'Prescription added successfully.')
            return redirect('staff')
    else:
        form = PrescriptionForm()

    return render(request, 'add_prescription.html', {'form': form})

@login_required(login_url='/login/')
def room_allocation(request):
    status_filter = request.GET.get('status')
    
    if status_filter in ['Available', 'Occupied']:
        rooms = RoomAllocation.objects.filter(status=status_filter)
    else:
        rooms = RoomAllocation.objects.all()
    
    return render(request, 'room_allocation.html', {
        'rooms': rooms,
    })

@login_required(login_url='/login/')
def add_room(request):
    if request.user.role != 'Admin':
        return redirect('login')
    if request.method == 'POST':
        form = RoomAllocationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('room_allocation')
    else:
        form = RoomAllocationForm()
    return render(request, 'add_room.html', {'form': form})

def edit_room(request, pk):
    room = get_object_or_404(RoomAllocation, pk=pk)
    if request.method == 'POST':
        form = RoomAllocationForm(request.POST, instance=room)
        if form.is_valid():
            form.save()
            return redirect('room_allocation')
    else:
        form = RoomAllocationForm(instance=room)
    return render(request, 'edit_room.html', {'form': form})
def delete_room(request, pk):
    room = get_object_or_404(RoomAllocation, pk=pk)
    room.delete()
    return redirect('room_allocation') 
def room_allocation_list(request):
    status_filter = request.GET.get('status')
    if status_filter in ['Available', 'Occupied']:
        rooms = RoomAllocation.objects.filter(status=status_filter)
    else:
        rooms = RoomAllocation.objects.all()
    return render(request, 'room_allocation.html', {'rooms': rooms})

@login_required(login_url='/login/')
def emergency_contacts(request):
    if request.user.role != 'Client':
        return redirect('login')

    contacts = EmergencyContact.objects.filter(client__user=request.user)

    if request.method == 'POST':
        form = EmergencyContactForm(request.POST)
        if form.is_valid():
            contact = form.save(commit=False)
            contact.client = request.user.client
            contact.save()
            return redirect('emergency_contacts')
    else:
        form = EmergencyContactForm()

    return render(request, 'emergency_contacts.html', {'contacts': contacts, 'form': form})

@login_required(login_url='/login/')
def delete_contact(request, contact_id):
    contact = get_object_or_404(EmergencyContact, id=contact_id, client__user=request.user)
    contact.delete()
    return redirect('emergency_contacts')

#staff scheduling 
@login_required
def staff_scheduling(request):
    selected_staff_id = request.GET.get('staff')
    schedules = StaffSchedule.objects.all()
    staff_list = Staff.objects.all()

    if selected_staff_id and selected_staff_id != "all":
        schedules = schedules.filter(staff__id=selected_staff_id)

    return render(request, 'staff_scheduling.html', {
        'schedules': schedules,
        'staff_list': staff_list,
        'selected_staff_id': selected_staff_id or "all"
    })

@login_required
def add_shift(request):
    if request.method == 'POST':
        form = StaffScheduleForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('staff_scheduling')
    else:
        form = StaffScheduleForm()
    return render(request, 'add_shift.html', {'form': form})

@login_required
def edit_shift(request, pk):
    schedule = get_object_or_404(StaffSchedule, pk=pk)
    form = StaffScheduleForm(request.POST or None, instance=schedule)
    if form.is_valid():
        form.save()
        return redirect('staff_scheduling')
    return render(request, 'edit_shift.html', {'form': form})

@login_required
def delete_shift(request, pk):
    schedule = get_object_or_404(StaffSchedule, pk=pk)
    schedule.delete()
    return redirect('staff_scheduling')
#billing_invoice
@login_required
def billing_invoice1(request):
    bills = Billing.objects.all()
    return render(request, 'billing_invoice1.html' , {"bills" : bills})


@login_required
def edit_billing(request , billing_id):
    bill = get_object_or_404(Billing , id=billing_id)

    if request.method == 'POST' :
        form = billingForm(request.POST , instance=bill)
        if form.is_valid():
            form.save()
            return redirect('billing_invoice')
        
    else:
        form = billingForm(instance=bill)
    
    return render(request, 'Billing_invoice1_edit.html' , {'form' : form})



@login_required
def delete_billing(request, billing_id):
    bill = get_object_or_404(Billing, id=billing_id)
    bill.delete()
    return redirect('billing_invoice')

#inventory_supplies 
def inventory_supplies(request):
    sort_order = request.GET.get('sort', 'asc')
    if sort_order == 'desc':
        items = InventoryItem.objects.order_by('-quantity')
    else:
        items = InventoryItem.objects.order_by('quantity')
    return render(request, 'inventory_supplies.html', {'items': items, 'sort_order': sort_order})
@login_required
def add_inventory_item(request):
    if request.method == 'POST':
        form = InventoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('inventory_supplies')
    else:
        form = InventoryForm()
    return render(request, 'add_inventory.html', {'form': form})

@login_required
def edit_inventory_item(request, pk):
    item = get_object_or_404(InventoryItem, pk=pk)
    form = InventoryForm(request.POST or None, instance=item)
    if form.is_valid():
        form.save()
        return redirect('inventory_supplies')
    return render(request, 'edit_inventory.html', {'form': form})

@login_required
def delete_inventory_item(request, pk):
    item = get_object_or_404(InventoryItem, pk=pk)
    item.delete()
    return redirect('inventory_supplies')

#serivce_tracking 
@login_required
def service_tracking(request):
    status_filter = request.GET.get('status')
    date_filter = request.GET.get('date')

    services = ServiceTracking.objects.all()

    if status_filter:
        services = services.filter(status=status_filter)

    if date_filter:
        services = services.filter(date=date_filter)

    return render(request, 'service_tracking.html', {
        'services': services,
        'selected_status': status_filter,
        'selected_date': date_filter
    })


@login_required
def add_service(request):
    if request.method == 'POST':
        form = ServiceTrackingForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('service_tracking')
    else:
        form = ServiceTrackingForm()
    return render(request, 'add_service.html', {'form': form})

@login_required
def edit_service(request, pk):
    service = get_object_or_404(ServiceTracking, pk=pk)
    form = ServiceTrackingForm(request.POST or None, instance=service)
    if form.is_valid():
        form.save()
        return redirect('service_tracking')
    return render(request, 'edit_service.html', {'form': form})

@login_required
def delete_service(request, pk):
    service = get_object_or_404(ServiceTracking, pk=pk)
    service.delete()
    return redirect('service_tracking')
#staff_management
@login_required
def staff_management(request):
    if request.user.role != 'Admin':
        messages.error(request, "Access denied.")
        return redirect('login')

    staff_list = Staff.objects.select_related('user').all()
    return render(request, 'staff_management.html', {'staff_list': staff_list})
@login_required
def edit_staff(request, staff_id):
    staff = get_object_or_404(Staff, id=staff_id)
    form = StaffForm(request.POST or None, instance=staff)
    if form.is_valid():
        form.save()
        return redirect('staff_management')
    return render(request, 'edit_staff.html', {'form': form, 'staff': staff})

@login_required
def delete_staff(request, staff_id):
    staff = get_object_or_404(Staff, id=staff_id)
    staff.user.delete()  
    staff.delete()       
    return redirect('staff_management')

#carelog
@login_required
def carelog_view(request):
    carelogs = CareLog.objects.all()
    return render(request, 'carelog.html',{'carelogs':carelogs})
#staff_dashboard
def staff_dashboard(request):
    return render(request, 'staff.html') 
#staff_inventory
def inventory(request):
    items = InventoryItem.objects.all()
    return render(request, 'staff_inventory.html',{'items': items})
#staff_appointment
def appointment(request):
    return render(request, 'staff_appointment.html')


#billing_client

@login_required(login_url='/login/')
def billing_invoice(request):
    if request.user.role != 'Client':
        return redirect('login')

    billing = Billing.objects.filter(client__user=request.user)
    return render(request, 'billing.html', {'billing': billing})
def view_billing(request, billing_id):
    billing = get_object_or_404(Billing, id=billing_id, client__user=request.user)
    return render(request, 'view_billing.html', {'billing': billing})

#view_prescription

@login_required(login_url='/login/')
def view_prescription(request, prescription_id):
    prescription = get_object_or_404(Prescription, id=prescription_id, client__user=request.user)
    return render(request, 'view_prescription.html', {'prescription': prescription})

#careprovider


@login_required(login_url='/login/')
def careprovider(request):
    if request.user.role != 'Client':
        messages.error(request, "Access denied.")
        return redirect('login')

    search_query = request.GET.get('search', '')

    if search_query:
        careproviders = AgedCareProvider.objects.filter(name__icontains=search_query)
    else:
        careproviders = AgedCareProvider.objects.all()

    return render(request, 'careprovider.html', {'agedcareproviders': careproviders})

@login_required(login_url='/login/')
def residentmanagement(request):
    return render(request, 'staff_resident_management.html')
   
@login_required(login_url='/login/')
def staff_service_tracking(request):
    return render(request, 'staff_service_tracking.html')

@login_required(login_url='/login/')
def staff_billing(request):
 bills = Billing.objects.all() # More efficient query
 return render(request, 'staff_billing.html', {'bills': bills})

def view_prescription(request, id):
    prescription = get_object_or_404(Prescription, id=id)
    return render(request, 'view_prescription.html', {'prescription': prescription})

