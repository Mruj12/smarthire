from django.contrib import admin
from .models import UserProfile, Category, JobListing, Application, SavedJob, ContactMessage, Interview, AppointmentLetter,RejectionNotice


@admin.register(JobListing)
class JobListingAdmin(admin.ModelAdmin):
    list_display = ['title', 'company_name', 'job_type', 'location', 'is_active', 'created_at']
    list_filter = ['job_type', 'is_active', 'category']
    search_fields = ['title', 'company_name']
    list_editable = ['is_active']

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['applicant', 'job', 'status', 'applied_at']
    list_filter = ['status']
    list_editable = ['status']

@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ['application', 'scheduled_date', 'scheduled_time', 'mode', 'status']
    list_filter = ['status', 'mode']

@admin.register(AppointmentLetter)
class AppointmentLetterAdmin(admin.ModelAdmin):
    list_display = ['application', 'job_title', 'company_name', 'joining_date', 'is_accepted']
    list_filter = ['is_accepted']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'phone']
    list_filter = ['role']

admin.site.register(Category)
admin.site.register(SavedJob)
admin.site.register(ContactMessage)

@admin.register(RejectionNotice)
class RejectionNoticeAdmin(admin.ModelAdmin):
    list_display = ['application', 'reason', 'sent_at', 'is_read']
    list_filter = ['reason', 'is_read']

