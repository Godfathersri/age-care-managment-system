from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import BaseUserManager
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone




#This class is essential for us to login to the admin pannel for Django framework.
class CustomUserManager(BaseUserManager):
    def create_user(self , email , password = None , **extra_fields):
        email = self.normalize_email(email)
        user = self.model(email = email)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self , email , password = None , **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'Admin')  

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        return self.create_user(email, password, **extra_fields)

# We use email instead of username
class CustomUser(AbstractUser):
    username = None  # We don’t need username – email is the login
    email = models.EmailField(unique=True)

    ROLE_CHOICES = (
        ('Client', 'Client'),
        ('Staff', 'Staff'),
        ('Admin', 'Admin'),
    )

    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    date_of_birth = models.DateField(null=True, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    id_number = models.CharField(max_length=20, blank=True, null=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'role']

    objects = CustomUserManager()

    def __str__(self):
        return f"{self.email} ({self.role})"
    



### ------------------------
### Main Domain Models
### ------------------------

# Info about aged care providers
class AgedCareProvider(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    provider_id = models.CharField(max_length=100, unique=True)
    type = models.CharField(max_length=50, choices=[('Nurse', 'Nurse'), ('HomeCare', 'HomeCare'), ('ResidentialCare', 'ResidentialCare')], default='Nurse')

    def __str__(self):
        return self.name

# Each Staff is linked to one CustomUser (who logs in), and belongs to a provider.
class Staff(models.Model):
    STAFF_ROLE_CHOICES = [
        ('Nurse', 'Nurse'),
        ('Cleaner', 'Cleaner'),
        ('Caregiver', 'Caregiver'),
        ('Cook', 'Cook'),
        ('AdminAssistant', 'Admin Assistant'),
    ]
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    provider = models.ForeignKey(AgedCareProvider, on_delete=models.CASCADE, related_name='staff')
    staff_id = models.CharField(max_length=100, unique=True)
    phone = models.CharField(max_length=20, blank=True)
    staff_role = models.CharField(max_length=50, choices=STAFF_ROLE_CHOICES, default='Caregiver')

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.staff_id}) - {self.staff_role}"

# Each Client is also linked to one CustomUser and a provider, and can be assigned to multiple staff.
class Client(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    provider = models.ForeignKey(AgedCareProvider, on_delete=models.CASCADE, related_name='clients')
    client_id = models.CharField(max_length=100, unique=True)
    staff_members = models.ManyToManyField(Staff, related_name='clients')
    room_number = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.client_id})"


# creating profiles for staff and client
@receiver(post_save, sender=CustomUser)
def create_profile_based_on_role(sender, instance, created, **kwargs):
    if not created:
        return  # only run this when the user is first created

    # Temporary logic: just assign the first provider in the database (for testing)
    # In a real system, you might pass provider info during signup
    provider = AgedCareProvider.objects.first()

    if instance.role == 'Staff':
        Staff.objects.create(
            user=instance,
            provider=provider,
            staff_id=f"STAFF{instance.id}",
            phone=instance.phone_number,
        )

    elif instance.role == 'Client':
        Client.objects.create(
            user=instance,
            provider=provider,
            client_id=f"CLIENT{instance.id}",
        )

    elif instance.role == 'AgedCareProvider':
        AgedCareProvider.objects.create(
            name=instance.first_name,
            email=instance.email,
            provider_id=f"PROVIDER{instance.id}",
            type='Nurse',  # Default type, can be changed later
        )



#This Model is for Room allocation 

class RoomAllocation(models.Model):

    Room_type = [
        ("Single" , "Single"),
        ("Shared" , "Shared"),
        ("Suite" , "Suite")
    ]

    Room_status = [
        ("Occupied" , "Occupied"),
        ("Available" , "Avalable"),
    ]

    room_number = models.CharField(max_length=20 , unique=True)
    Room_type = models.CharField(max_length=20 , choices=Room_type)
    client = models.OneToOneField(Client, on_delete=models.SET_NULL , null= True , blank= True , related_name='room')
    assigned_staff = models.ForeignKey(Staff, on_delete=models.SET_NULL , null= True , blank= True , related_name='rooms')
    status = models.CharField(max_length=30 , choices=Room_status , default="Avalible")

    def __str__(self):
        return f"Room {self.room_number} - {self.status}"

class Prescription(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='prescriptions')
    prescribed_by = models.ForeignKey(Staff, on_delete=models.SET_NULL, null=True, blank=True)
    medicine_name = models.CharField(max_length=100)
    dosage = models.CharField(max_length=50)
    instructions = models.TextField()
    date_issued = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.medicine_name} for {self.client.user.first_name} on {self.date_issued}"
class EmergencyContact(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    relation = models.CharField(max_length=50)
    
    
class StaffSchedule(models.Model):
    SHIFT_TYPES = [
        ('Morning', 'Morning'),
        ('Afternoon', 'Afternoon'),
        ('Night', 'Night'),
    ]

    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='schedules')
    date = models.DateField(default=timezone.now)
    shift_type = models.CharField(max_length=20, choices=SHIFT_TYPES)
    start_time = models.TimeField()
    end_time = models.TimeField()

    def __str__(self):
        return f"{self.staff.user.get_full_name()} - {self.shift_type} on {self.date}"

#This is for billing data #
class Billing(models.Model):

    status_choice = {
        ("Paid" , "Paid"),
        ("Pending" , "Pending"),
        ("Overdue" , "overdue"),
    }


    client = models.ForeignKey(Client , on_delete=models.CASCADE , related_name= "Billing")
    date_issued = models.DateField(default = timezone.now)
    service_discription = models.TextField()
    amount = models.DecimalField(max_digits= 10 , decimal_places= 2)
    status = models.CharField(max_length= 20 , choices= status_choice , default="Pending")

    def __str__(self):
        return f"Bill #{self.id} - {self.client.user.get_full_name()}"

# This model is for Inventory and Supplies

class InventoryItem(models.Model):
    CATEGORY_CHOICES = [
        ("Medical", "Medical"),
        ("Food", "Food"),
        ("Cleaning", "Cleaning"),
        ("Other", "Other")
    ]

    item_name = models.CharField(max_length=100)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    quantity = models.PositiveIntegerField()
    restock_level = models.PositiveIntegerField()
    supplier = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.item_name} ({self.quantity})"


# This model is for Care Logs
class CareLog(models.Model):
    STATUS_CHOICES = [
        ("Active", "Active"),
        ("Inactive", "Inactive"),
        ("Pending", "Pending"),
    ]

    name = models.CharField(max_length=100)
    client_id = models.CharField(max_length=20, unique=True)
    gender = models.CharField(max_length=10)
    age = models.PositiveIntegerField()
    registration_date = models.DateField(auto_now_add=True)
    registration_time = models.TimeField(auto_now_add=True)
    note = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="Pending")

    def __str__(self):
        return f"{self.name} ({self.client_id}) - {self.status}"

class ServiceTracking(models.Model):
    SERVICE_TYPES = [
        ('Cleaning', 'Cleaning'),
        ('Feeding', 'Feeding'),
        ('Medical', 'Medical'),
        ('Personal Care', 'Personal Care'),
    ]

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    staff = models.ForeignKey(Staff, on_delete=models.SET_NULL, null=True, blank=True)
    service_type = models.CharField(max_length=50, choices=SERVICE_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    date = models.DateField(default=timezone.now)

    def __str__(self):
        return f"{self.service_type} for {self.client.user.get_full_name()} on {self.date}"

# This model is for client and staff appointment
class Appointment(models.Model):
    STATUS_CHOICES = [
        ("Scheduled", "Scheduled"),
        ("Completed", "Completed"),
        ("Cancelled", "Cancelled"),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='appointments')
    practitioner = models.ForeignKey(Staff, on_delete=models.SET_NULL, null=True, blank=True, related_name='appointments')
    appointment_date = models.DateField(default=timezone.now)
    appointment_time = models.TimeField()
    note = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Scheduled")

    def __str__(self):
        return f"Appointment with {self.client.user.get_full_name()} and {self.practitioner.user.get_full_name()} on {self.appointment_date}"