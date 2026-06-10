from django.db import models
from django.utils import timezone
from accounts.models import User
import uuid


class Category(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=50, default='🏛️')
    description = models.TextField(blank=True)
    department = models.CharField(max_length=100)
    sla_days = models.IntegerField(default=7, help_text='Expected resolution in days')
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class Complaint(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_ASSIGNED = 'assigned'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_RESOLVED = 'resolved'
    STATUS_CLOSED = 'closed'
    STATUS_REJECTED = 'rejected'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_ASSIGNED, 'Assigned'),
        (STATUS_IN_PROGRESS, 'In Progress'),
        (STATUS_RESOLVED, 'Resolved'),
        (STATUS_CLOSED, 'Closed'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    PRIORITY_LOW = 'low'
    PRIORITY_MEDIUM = 'medium'
    PRIORITY_HIGH = 'high'
    PRIORITY_URGENT = 'urgent'

    PRIORITY_CHOICES = [
        (PRIORITY_LOW, 'Low'),
        (PRIORITY_MEDIUM, 'Medium'),
        (PRIORITY_HIGH, 'High'),
        (PRIORITY_URGENT, 'Urgent'),
    ]

    complaint_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    tracking_number = models.CharField(max_length=20, unique=True, editable=False)

    citizen = models.ForeignKey(User, on_delete=models.CASCADE, related_name='complaints')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    assigned_officer = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='assigned_complaints', limit_choices_to={'role': 'officer'}
    )

    title = models.CharField(max_length=200)
    description = models.TextField()
    location = models.CharField(max_length=300)
    ward_number = models.CharField(max_length=10, blank=True)
    landmark = models.CharField(max_length=200, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default=PRIORITY_MEDIUM)

    image = models.ImageField(upload_to='complaints/images/', blank=True, null=True)
    document = models.FileField(upload_to='complaints/docs/', blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    due_date = models.DateTimeField(null=True, blank=True)

    citizen_rating = models.IntegerField(null=True, blank=True, choices=[(i, i) for i in range(1, 6)])
    citizen_feedback = models.TextField(blank=True)

    is_escalated = models.BooleanField(default=False)
    views_count = models.IntegerField(default=0)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.tracking_number:
            import random
            self.tracking_number = f"MC{timezone.now().strftime('%Y%m')}{random.randint(10000, 99999)}"
        if self.status == self.STATUS_RESOLVED and not self.resolved_at:
            self.resolved_at = timezone.now()
        if self.category and not self.due_date:
            from datetime import timedelta
            self.due_date = timezone.now() + timedelta(days=self.category.sla_days)
        super().save(*args, **kwargs)

    @property
    def is_overdue(self):
        if self.due_date and self.status not in [self.STATUS_RESOLVED, self.STATUS_CLOSED]:
            return timezone.now() > self.due_date
        return False

    @property
    def days_open(self):
        end = self.resolved_at or timezone.now()
        return (end - self.created_at).days

    def __str__(self):
        return f"[{self.tracking_number}] {self.title}"


class ComplaintUpdate(models.Model):
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name='updates')
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE)
    old_status = models.CharField(max_length=20, blank=True)
    new_status = models.CharField(max_length=20, blank=True)
    remarks = models.TextField()
    attachment = models.FileField(upload_to='updates/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_public = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Update on {self.complaint.tracking_number} by {self.updated_by}"


class Notification(models.Model):
    TYPE_STATUS = 'status_change'
    TYPE_ASSIGNED = 'assigned'
    TYPE_RESOLVED = 'resolved'
    TYPE_REMINDER = 'reminder'

    TYPE_CHOICES = [
        (TYPE_STATUS, 'Status Change'),
        (TYPE_ASSIGNED, 'Complaint Assigned'),
        (TYPE_RESOLVED, 'Complaint Resolved'),
        (TYPE_REMINDER, 'Reminder'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, null=True, blank=True)
    type = models.CharField(max_length=30, choices=TYPE_CHOICES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} → {self.user}"
