from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('jobs/', views.job_list_view, name='job_list'),
    path('jobs/<int:pk>/', views.job_detail_view, name='job_detail'),
    path('jobs/<int:pk>/apply/', views.apply_view, name='apply'),
    path('jobs/<int:pk>/save/', views.save_job_view, name='save_job'),
    path('dashboard/seeker/', views.seeker_dashboard_view, name='seeker_dashboard'),
    path('dashboard/employer/', views.employer_dashboard_view, name='employer_dashboard'),
    path('post-job/', views.post_job_view, name='post_job'),
    path('jobs/<int:pk>/edit/', views.edit_job_view, name='edit_job'),
    path('jobs/<int:pk>/delete/', views.delete_job_view, name='delete_job'),
    path('jobs/<int:pk>/applicants/', views.applicants_view, name='applicants'),
    path('applications/<int:app_id>/status/', views.update_status_view, name='update_status'),
    path('profile/', views.profile_view, name='profile'),
    path('contact/', views.contact_view, name='contact'),
    path('applications/<int:app_id>/schedule-interview/', views.schedule_interview_view, name='schedule_interview'),
    path('applications/<int:app_id>/send-letter/', views.send_appointment_letter_view, name='send_appointment_letter'),
    path('dashboard/my-interviews/', views.my_interviews_view, name='my_interviews'),
    path('applications/<int:app_id>/my-letter/', views.my_appointment_letter_view, name='my_appointment_letter'),
    path('applications/<int:app_id>/send-rejection/', views.send_rejection_view, name='send_rejection'),
    path('applications/<int:app_id>/rejection-notice/', views.my_rejection_notice_view, name='my_rejection_notice'),
]
