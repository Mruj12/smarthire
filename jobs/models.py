from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    ROLE_CHOICES = [('jobseeker', 'Job Seeker'), ('employer', 'Employer')]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='userprofile')
    role = models.CharField(choices=ROLE_CHOICES, max_length=10, default='jobseeker')
    phone = models.CharField(max_length=15, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bio = models.TextField(blank=True)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=50, blank=True)

    class Meta:
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class JobListing(models.Model):
    JOB_TYPES = [
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('remote', 'Remote'),
        ('internship', 'Internship'),
        ('contract', 'Contract'),
    ]
    title = models.CharField(max_length=200)
    employer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='jobs_posted')
    company_name = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    job_type = models.CharField(choices=JOB_TYPES, max_length=20, default='full_time')
    location = models.CharField(max_length=200)
    salary = models.CharField(max_length=100, blank=True)
    description = models.TextField()
    requirements = models.TextField(blank=True)
    skills = models.CharField(max_length=300, blank=True)
    deadline = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} at {self.company_name}"

    class Meta:
        ordering = ['-created_at']


class Application(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('reviewed', 'Reviewed'),
        ('shortlisted', 'Shortlisted'),
        ('rejected', 'Rejected'),
        ('hired', 'Hired'),
    ]
    job = models.ForeignKey(JobListing, on_delete=models.CASCADE, related_name='applications')
    applicant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='my_applications')
    cover_letter = models.TextField(blank=True)
    resume = models.FileField(upload_to='applications/', blank=True, null=True)
    status = models.CharField(choices=STATUS_CHOICES, max_length=20, default='pending')
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('job', 'applicant')

    def __str__(self):
        return f"{self.applicant.username} - {self.job.title}"


class SavedJob(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_jobs')
    job = models.ForeignKey(JobListing, on_delete=models.CASCADE)
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'job')


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.name}"
    

class Interview(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    MODE_CHOICES = [
        ('online', 'Online / Video Call'),
        ('in_person', 'In Person'),
        ('phone', 'Phone Call'),
    ]
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='interview')
    scheduled_date = models.DateField()
    scheduled_time = models.TimeField()
    mode = models.CharField(choices=MODE_CHOICES, max_length=20, default='online')
    location_or_link = models.CharField(max_length=300, blank=True, help_text='Meeting link or office address')
    notes = models.TextField(blank=True)
    status = models.CharField(choices=STATUS_CHOICES, max_length=20, default='scheduled')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Interview for {self.application.applicant.username} - {self.scheduled_date}"


class AppointmentLetter(models.Model):
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='appointment_letter')
    job_title = models.CharField(max_length=200)
    company_name = models.CharField(max_length=200)
    salary_offered = models.CharField(max_length=100, blank=True)
    joining_date = models.DateField()
    offer_message = models.TextField()
    issued_at = models.DateTimeField(auto_now_add=True)
    is_accepted = models.BooleanField(null=True, blank=True)  # None=pending, True=accepted, False=declined

    def __str__(self):
        return f"Offer Letter - {self.application.applicant.username} for {self.job_title}"

class RejectionNotice(models.Model):
    REASON_CHOICES = [
        ('interview_failed', 'Did not clear the interview'),
        ('overqualified', 'Overqualified for the role'),
        ('underqualified', 'Skills did not match requirements'),
        ('position_filled', 'Position already filled'),
        ('cultural_fit', 'Not the right cultural fit'),
        ('other', 'Other reason'),
    ]
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='rejection_notice')
    reason = models.CharField(choices=REASON_CHOICES, max_length=30)
    custom_message = models.TextField(blank=True)
    sent_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"Rejection for {self.application.applicant.username} - {self.get_reason_display()}"
    

    @receiver(post_save, sender=User)
    def create_user_profile(sender, instance, created, **kwargs):
        if created:
            UserProfile.objects.get_or_create(user=instance)