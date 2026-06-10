from django.contrib import admin
from .models import Complaint, ComplaintUpdate, Category, Notification


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'department', 'sla_days', 'is_active']
    list_filter = ['is_active', 'department']


class ComplaintUpdateInline(admin.TabularInline):
    model = ComplaintUpdate
    extra = 0
    readonly_fields = ['created_at', 'updated_by']


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ['tracking_number', 'title', 'citizen', 'category', 'status', 'priority', 'created_at']
    list_filter = ['status', 'priority', 'category', 'ward_number']
    search_fields = ['tracking_number', 'title', 'citizen__username', 'location']
    readonly_fields = ['tracking_number', 'complaint_id', 'created_at', 'updated_at']
    inlines = [ComplaintUpdateInline]
    date_hierarchy = 'created_at'


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'type', 'is_read', 'created_at']
    list_filter = ['type', 'is_read']
