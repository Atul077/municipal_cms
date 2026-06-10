from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
from complaints.models import Complaint, Category, Notification


@login_required
def dashboard(request):
    user = request.user

    if user.is_admin_user():
        return admin_dashboard(request)
    elif user.is_officer():
        return officer_dashboard(request)
    else:
        return citizen_dashboard(request)


def citizen_dashboard(request):
    user = request.user
    complaints = Complaint.objects.filter(citizen=user).select_related('category')
    notifications = Notification.objects.filter(user=user, is_read=False)[:5]

    stats = {
        'total': complaints.count(),
        'pending': complaints.filter(status='pending').count(),
        'in_progress': complaints.filter(status__in=['assigned', 'in_progress']).count(),
        'resolved': complaints.filter(status__in=['resolved', 'closed']).count(),
        'rejected': complaints.filter(status='rejected').count(),
    }
    recent = complaints[:6]
    return render(request, 'dashboard/citizen.html', {
        'stats': stats, 'recent_complaints': recent, 'notifications': notifications
    })


def officer_dashboard(request):
    user = request.user
    assigned = Complaint.objects.filter(assigned_officer=user).select_related('category', 'citizen')
    notifications = Notification.objects.filter(user=user, is_read=False)[:5]

    stats = {
        'total_assigned': assigned.count(),
        'pending': assigned.filter(status__in=['assigned', 'pending']).count(),
        'in_progress': assigned.filter(status='in_progress').count(),
        'resolved_today': assigned.filter(
            status='resolved',
            resolved_at__date=timezone.now().date()
        ).count(),
        'overdue': sum(1 for c in assigned if c.is_overdue),
    }
    urgent = assigned.filter(priority='urgent', status__in=['pending', 'assigned', 'in_progress'])
    recent = assigned.order_by('-updated_at')[:8]

    return render(request, 'dashboard/officer.html', {
        'stats': stats, 'urgent_complaints': urgent,
        'recent_complaints': recent, 'notifications': notifications
    })


def admin_dashboard(request):
    all_complaints = Complaint.objects.all()
    notifications = Notification.objects.filter(user=request.user, is_read=False)[:5]
    today = timezone.now().date()
    week_ago = timezone.now() - timedelta(days=7)

    stats = {
        'total': all_complaints.count(),
        'pending': all_complaints.filter(status='pending').count(),
        'in_progress': all_complaints.filter(status__in=['assigned', 'in_progress']).count(),
        'resolved': all_complaints.filter(status__in=['resolved', 'closed']).count(),
        'today': all_complaints.filter(created_at__date=today).count(),
        'this_week': all_complaints.filter(created_at__gte=week_ago).count(),
        'overdue': sum(1 for c in all_complaints.filter(
            status__in=['pending', 'assigned', 'in_progress']
        ) if c.is_overdue),
        'unassigned': all_complaints.filter(status='pending', assigned_officer__isnull=True).count(),
    }

    by_category = Category.objects.annotate(
        complaint_count=Count('complaint')
    ).order_by('-complaint_count')[:6]

    by_status = [
        {'label': s[1], 'count': all_complaints.filter(status=s[0]).count(), 'key': s[0]}
        for s in Complaint.STATUS_CHOICES
    ]

    recent = all_complaints.select_related('citizen', 'category', 'assigned_officer')[:10]
    urgent_unassigned = all_complaints.filter(
        status='pending', assigned_officer__isnull=True
    ).order_by('-priority', '-created_at')[:5]

    # Daily complaints this week
    daily_data = []
    for i in range(6, -1, -1):
        day = timezone.now() - timedelta(days=i)
        count = all_complaints.filter(created_at__date=day.date()).count()
        daily_data.append({'day': day.strftime('%a'), 'count': count})

    return render(request, 'dashboard/admin.html', {
        'stats': stats,
        'by_category': by_category,
        'by_status': by_status,
        'recent_complaints': recent,
        'urgent_unassigned': urgent_unassigned,
        'daily_data': daily_data,
        'notifications': notifications,
    })
