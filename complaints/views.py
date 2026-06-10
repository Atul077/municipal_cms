from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.http import JsonResponse
from django.utils import timezone
from .models import Complaint, ComplaintUpdate, Notification, Category
from .forms import ComplaintForm, ComplaintUpdateForm, AssignOfficerForm, FeedbackForm, ComplaintFilterForm


def notify_user(user, complaint, notif_type, title, message):
    Notification.objects.create(
        user=user, complaint=complaint,
        type=notif_type, title=title, message=message
    )


@login_required
def submit_complaint(request):
    form = ComplaintForm(request.POST or None, request.FILES or None)
    if request.method == 'POST':
        if form.is_valid():
            complaint = form.save(commit=False)
            complaint.citizen = request.user
            if not complaint.ward_number:
                complaint.ward_number = request.user.ward_number
            complaint.save()
            notify_user(
                request.user, complaint, Notification.TYPE_STATUS,
                'Complaint Submitted',
                f'Your complaint #{complaint.tracking_number} has been successfully registered.'
            )
            messages.success(request, f'Complaint submitted! Tracking ID: {complaint.tracking_number}')
            return redirect('complaint_detail', pk=complaint.pk)
    categories = Category.objects.filter(is_active=True)
    return render(request, 'complaints/submit.html', {'form': form, 'categories': categories})


@login_required
def my_complaints(request):
    qs = Complaint.objects.filter(citizen=request.user).select_related('category', 'assigned_officer')
    filter_form = ComplaintFilterForm(request.GET)
    if filter_form.is_valid():
        d = filter_form.cleaned_data
        if d.get('status'):
            qs = qs.filter(status=d['status'])
        if d.get('category'):
            qs = qs.filter(category=d['category'])
        if d.get('priority'):
            qs = qs.filter(priority=d['priority'])
        if d.get('search'):
            qs = qs.filter(Q(tracking_number__icontains=d['search']) | Q(title__icontains=d['search']))

    stats = {
        'total': qs.count(),
        'pending': qs.filter(status='pending').count(),
        'in_progress': qs.filter(status__in=['assigned', 'in_progress']).count(),
        'resolved': qs.filter(status__in=['resolved', 'closed']).count(),
    }
    return render(request, 'complaints/my_complaints.html', {
        'complaints': qs, 'filter_form': filter_form, 'stats': stats
    })


@login_required
def complaint_detail(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk)

    # Access control
    user = request.user
    if not (user == complaint.citizen or user == complaint.assigned_officer or user.is_admin_user() or user.is_officer()):
        messages.error(request, 'Access denied.')
        return redirect('my_complaints')

    complaint.views_count += 1
    complaint.save(update_fields=['views_count'])

    updates = complaint.updates.filter(is_public=True).select_related('updated_by')
    update_form = None
    assign_form = None
    feedback_form = None

    if user.is_admin_user():
        update_form = ComplaintUpdateForm(complaint=complaint)
        assign_form = AssignOfficerForm(instance=complaint)
    elif user.is_officer() and user == complaint.assigned_officer:
        update_form = ComplaintUpdateForm(complaint=complaint)

    if complaint.status == 'resolved' and user == complaint.citizen and not complaint.citizen_rating:
        feedback_form = FeedbackForm(instance=complaint)

    return render(request, 'complaints/detail.html', {
        'complaint': complaint,
        'updates': updates,
        'update_form': update_form,
        'assign_form': assign_form,
        'feedback_form': feedback_form,
    })


@login_required
def update_complaint(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk)
    user = request.user

    if not (user.is_admin_user() or (user.is_officer() and user == complaint.assigned_officer)):
        messages.error(request, 'Permission denied.')
        return redirect('complaint_detail', pk=pk)

    if request.method == 'POST':
        form = ComplaintUpdateForm(request.POST, request.FILES, complaint=complaint)
        if form.is_valid():
            update = form.save(commit=False)
            update.complaint = complaint
            update.updated_by = user
            update.old_status = complaint.status
            update.save()

            if update.new_status and update.new_status != complaint.status:
                complaint.status = update.new_status
                complaint.save()
                notify_user(
                    complaint.citizen, complaint, Notification.TYPE_STATUS,
                    f'Complaint Status Updated',
                    f'Your complaint #{complaint.tracking_number} is now {complaint.get_status_display()}.'
                )

            messages.success(request, 'Complaint updated successfully.')
    return redirect('complaint_detail', pk=pk)


@login_required
def assign_complaint(request, pk):
    if not request.user.is_admin_user():
        messages.error(request, 'Permission denied.')
        return redirect('complaint_detail', pk=pk)

    complaint = get_object_or_404(Complaint, pk=pk)
    if request.method == 'POST':
        form = AssignOfficerForm(request.POST, instance=complaint)
        if form.is_valid():
            complaint = form.save(commit=False)
            if complaint.status == Complaint.STATUS_PENDING:
                complaint.status = Complaint.STATUS_ASSIGNED
            complaint.save()

            if complaint.assigned_officer:
                notify_user(
                    complaint.assigned_officer, complaint, Notification.TYPE_ASSIGNED,
                    'New Complaint Assigned',
                    f'Complaint #{complaint.tracking_number} has been assigned to you.'
                )
                notify_user(
                    complaint.citizen, complaint, Notification.TYPE_ASSIGNED,
                    'Officer Assigned',
                    f'An officer has been assigned to your complaint #{complaint.tracking_number}.'
                )
            messages.success(request, 'Complaint assigned successfully.')
    return redirect('complaint_detail', pk=pk)


@login_required
def submit_feedback(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk, citizen=request.user)
    if request.method == 'POST':
        form = FeedbackForm(request.POST, instance=complaint)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thank you for your feedback!')
    return redirect('complaint_detail', pk=pk)


def track_complaint(request):
    """Public tracking page — no login required."""
    complaint = None
    error = None
    tracking_number = (
        request.POST.get('tracking_number') or request.GET.get('tracking', '')
    ).strip()

    if tracking_number:
        try:
            complaint = Complaint.objects.select_related(
                'category', 'assigned_officer'
            ).get(tracking_number__iexact=tracking_number)
        except Complaint.DoesNotExist:
            error = f'No complaint found with tracking number: {tracking_number}'

    return render(request, 'complaints/track.html', {
        'complaint': complaint,
        'error': error,
        'tracking_number': tracking_number,
    })


@login_required
def mark_notification_read(request, pk):
    notif = get_object_or_404(Notification, pk=pk, user=request.user)
    notif.is_read = True
    notif.save()
    return JsonResponse({'status': 'ok'})


@login_required
def all_complaints_officer(request):
    """Officer: view assigned complaints"""
    user = request.user
    if not (user.is_officer() or user.is_admin_user()):
        return redirect('my_complaints')

    if user.is_admin_user():
        qs = Complaint.objects.all()
    else:
        qs = Complaint.objects.filter(assigned_officer=user)

    qs = qs.select_related('citizen', 'category', 'assigned_officer')

    filter_form = ComplaintFilterForm(request.GET)
    if filter_form.is_valid():
        d = filter_form.cleaned_data
        if d.get('status'):
            qs = qs.filter(status=d['status'])
        if d.get('category'):
            qs = qs.filter(category=d['category'])
        if d.get('priority'):
            qs = qs.filter(priority=d['priority'])
        if d.get('search'):
            qs = qs.filter(Q(tracking_number__icontains=d['search']) | Q(title__icontains=d['search']))
        if d.get('ward'):
            qs = qs.filter(ward_number=d['ward'])

    return render(request, 'complaints/officer_complaints.html', {
        'complaints': qs, 'filter_form': filter_form
    })
