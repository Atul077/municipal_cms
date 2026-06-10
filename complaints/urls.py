from django.urls import path
from . import views

urlpatterns = [
    path('submit/', views.submit_complaint, name='submit_complaint'),
    path('my/', views.my_complaints, name='my_complaints'),
    path('track/', views.track_complaint, name='track_complaint'),
    path('<int:pk>/', views.complaint_detail, name='complaint_detail'),
    path('<int:pk>/update/', views.update_complaint, name='update_complaint'),
    path('<int:pk>/assign/', views.assign_complaint, name='assign_complaint'),
    path('<int:pk>/feedback/', views.submit_feedback, name='submit_feedback'),
    path('all/', views.all_complaints_officer, name='all_complaints'),
    path('notifications/<int:pk>/read/', views.mark_notification_read, name='mark_notification_read'),
]
