from django.contrib import admin
from .models import CustomUser , RoomAllocation, AgedCareProvider , Staff , Client, Prescription , Billing , CareLog , InventoryItem

# Register your models here.
admin.site.register(CustomUser)
admin.site.register(RoomAllocation)
admin.site.register(AgedCareProvider)
admin.site.register(Staff)
admin.site.register(Client)
admin.site.register(Prescription)
admin.site.register(Billing)
admin.site.register(CareLog)
admin.site.register(InventoryItem)

