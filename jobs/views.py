from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from .models import JobListing, Category, Application, SavedJob, UserProfile, ContactMessage, Interview, AppointmentLetter,RejectionNotice
from .forms import RegisterForm, LoginForm, JobListingForm, ApplicationForm, ContactForm, ProfileForm, InterviewForm, AppointmentLetterForm,RejectionNoticeForm


def home_view(request):
    recent_jobs = JobListing.objects.filter(is_active=True).order_by('-created_at')[:6]
    categories = Category.objects.all()
    total_jobs = JobListing.objects.filter(is_active=True).count()
    total_companies = JobListing.objects.filter(is_active=True).values('company_name').distinct().count()
    total_candidates = Application.objects.values('applicant').distinct().count()
    return render(request, 'home.html', {
        'recent_jobs': recent_jobs,
        'categories': categories,
        'total_jobs': total_jobs,
        'total_companies': total_companies,
        'total_candidates': total_candidates,
    })




def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            try:
                if user.userprofile.role == 'employer':
                    return redirect('employer_dashboard')
                else:
                    return redirect('seeker_dashboard')
            except UserProfile.DoesNotExist:
                return redirect('seeker_dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()

            # Get role safely
            role = request.POST.get('role')
            if role not in ['seeker', 'employer']:
                role = 'seeker'

            profile, created = UserProfile.objects.get_or_create(user=user)
            profile.role = role
            profile.save()

            login(request, user)
            messages.success(request, f'Account created successfully! Welcome {user.username}')

            if role == 'employer':
                return redirect('employer_dashboard')
            else:
                return redirect('seeker_dashboard')

        else:
            messages.error(request, 'Please correct the errors below.')

    else:
        form = RegisterForm()

    return render(request, 'register.html', {'form': form})

def job_list_view(request):
    jobs = JobListing.objects.filter(is_active=True)
    q = request.GET.get('q', '')
    location = request.GET.get('location', '')
    category_slug = request.GET.get('category', '')
    job_type = request.GET.get('job_type', '')

    if q:
        jobs = jobs.filter(Q(title__icontains=q) | Q(company_name__icontains=q) | Q(skills__icontains=q))
    if location:
        jobs = jobs.filter(location__icontains=location)
    if category_slug:
        jobs = jobs.filter(category__slug=category_slug)
    if job_type:
        jobs = jobs.filter(job_type=job_type)

    paginator = Paginator(jobs, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'jobs.html', {
        'page_obj': page_obj,
        'categories': Category.objects.all(),
        'job_types': JobListing.JOB_TYPES,
        'q': q,
        'location': location,
        'category_slug': category_slug,
        'job_type': job_type,
        'total_results': jobs.count(),
    })


def job_detail_view(request, pk):
    job = get_object_or_404(JobListing, pk=pk, is_active=True)
    has_applied = False
    is_saved = False
    if request.user.is_authenticated:
        has_applied = Application.objects.filter(job=job, applicant=request.user).exists()
        is_saved = SavedJob.objects.filter(job=job, user=request.user).exists()
    related_jobs = JobListing.objects.filter(category=job.category, is_active=True).exclude(pk=pk)[:3]
    return render(request, 'job_detail.html', {
        'job': job,
        'has_applied': has_applied,
        'is_saved': is_saved,
        'related_jobs': related_jobs,
    })


@login_required
def apply_view(request, pk):
    job = get_object_or_404(JobListing, pk=pk, is_active=True)
    try:
        profile = request.user.userprofile
        if profile.role != 'seeker':
            messages.error(request, 'Only job seekers can apply for jobs.')
            return redirect('job_detail', pk=pk)
    except UserProfile.DoesNotExist:
        pass

    if Application.objects.filter(job=job, applicant=request.user).exists():
        messages.warning(request, 'You have already applied for this job.')
        return redirect('job_detail', pk=pk)

    if request.method == 'POST':
        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.applicant = request.user
            if not application.resume:
                try:
                    if request.user.userprofile.resume:
                        application.resume = request.user.userprofile.resume
                except Exception:
                    pass
            application.save()
            messages.success(request, 'Application submitted successfully!')
            return redirect('job_detail', pk=pk)
    else:
        form = ApplicationForm()
    return render(request, 'apply.html', {'form': form, 'job': job})


@login_required
def save_job_view(request, pk):
    job = get_object_or_404(JobListing, pk=pk)
    saved, created = SavedJob.objects.get_or_create(user=request.user, job=job)
    if not created:
        saved.delete()
        messages.info(request, 'Job removed from saved list.')
    else:
        messages.success(request, 'Job saved successfully!')
    return redirect(request.META.get('HTTP_REFERER', 'job_list'))


@login_required
def seeker_dashboard_view(request):
    try:
        profile = request.user.userprofile
        if profile.role == 'employer':
            return redirect('employer_dashboard')
    except UserProfile.DoesNotExist:
        UserProfile.objects.create(user=request.user, role='seeker')

    my_applications = Application.objects.filter(applicant=request.user).select_related('job').order_by('-applied_at')
    saved_jobs = SavedJob.objects.filter(user=request.user).select_related('job')
    status_counts = {
        'pending': my_applications.filter(status='pending').count(),
        'shortlisted': my_applications.filter(status='shortlisted').count(),
        'hired': my_applications.filter(status='hired').count(),
        'rejected': my_applications.filter(status='rejected').count(),
    }
    return render(request, 'seeker_dashboard.html', {
        'my_applications': my_applications,
        'saved_jobs': saved_jobs,
        'status_counts': status_counts,
        'profile': request.user.userprofile,
    })


@login_required
def employer_dashboard_view(request):
    try:
        profile = request.user.userprofile
        if profile.role != 'employer':
            return redirect('seeker_dashboard')
    except UserProfile.DoesNotExist:
        messages.error(request, 'Profile not found.')
        return redirect('home')

    my_jobs = JobListing.objects.filter(employer=request.user).annotate(app_count=Count('applications')).order_by('-created_at')
    total_applications = Application.objects.filter(job__employer=request.user).count()
    return render(request, 'employer_dashboard.html', {
        'my_jobs': my_jobs,
        'total_applications': total_applications,
        'total_jobs': my_jobs.count(),
    })


@login_required
def post_job_view(request):
    try:
        if request.user.userprofile.role != 'employer':
            messages.error(request, 'Only employers can post jobs.')
            return redirect('home')
    except UserProfile.DoesNotExist:
        messages.error(request, 'Profile not found.')
        return redirect('home')

    if request.method == 'POST':
        form = JobListingForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.employer = request.user
            job.save()
            messages.success(request, 'Job posted successfully!')
            return redirect('employer_dashboard')
    else:
        form = JobListingForm()
    return render(request, 'post_job.html', {'form': form})


@login_required
def edit_job_view(request, pk):
    job = get_object_or_404(JobListing, pk=pk, employer=request.user)
    if request.method == 'POST':
        form = JobListingForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, 'Job updated successfully!')
            return redirect('employer_dashboard')
    else:
        form = JobListingForm(instance=job)
    return render(request, 'post_job.html', {'form': form, 'editing': True, 'job': job})


@login_required
def delete_job_view(request, pk):
    job = get_object_or_404(JobListing, pk=pk, employer=request.user)
    if request.method == 'POST':
        job.delete()
        messages.success(request, 'Job deleted.')
        return redirect('employer_dashboard')
    return render(request, 'confirm_delete.html', {'job': job})


@login_required
def applicants_view(request, pk):
    job = get_object_or_404(JobListing, pk=pk, employer=request.user)
    applications = job.applications.select_related('applicant__userprofile').order_by('-applied_at')
    return render(request, 'applicants.html', {'job': job, 'applications': applications})


@login_required
def update_status_view(request, app_id):
    application = get_object_or_404(Application, pk=app_id, job__employer=request.user)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        valid = [s[0] for s in Application.STATUS_CHOICES]
        if new_status in valid:
            application.status = new_status
            application.save()
            messages.success(request, f'Status updated to {new_status}.')
    return redirect('applicants', pk=application.job.pk)


@login_required
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            request.user.first_name = request.POST.get('first_name', '')
            request.user.last_name = request.POST.get('last_name', '')
            request.user.email = request.POST.get('email', '')
            request.user.save()
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile, initial={
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
        })
    return render(request, 'profile.html', {'form': form, 'profile': profile})


def contact_view(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Message sent! We'll get back to you soon.")
            return redirect('contact')
    else:
        form = ContactForm()
    return render(request, 'contact.html', {'form': form})

# ── EMPLOYER: Schedule Interview for a shortlisted applicant ──
@login_required
def schedule_interview_view(request, app_id):
    application = get_object_or_404(Application, pk=app_id, job__employer=request.user)

    # Only allow scheduling if application is shortlisted
    if application.status != 'shortlisted':
        messages.error(request, 'You can only schedule interviews for shortlisted candidates.')
        return redirect('applicants', pk=application.job.pk)

    # Check if interview already exists
    existing = Interview.objects.filter(application=application).first()

    if request.method == 'POST':
        form = InterviewForm(request.POST, instance=existing)
        if form.is_valid():
            interview = form.save(commit=False)
            interview.application = application
            interview.save()
            # Update application status to reflect interview scheduled
            application.status = 'shortlisted'
            application.save()
            messages.success(request, f'Interview scheduled for {application.applicant.username} on {interview.scheduled_date}!')
            return redirect('applicants', pk=application.job.pk)
    else:
        form = InterviewForm(instance=existing)

    return render(request, 'schedule_interview.html', {
        'form': form,
        'application': application,
        'existing': existing,
    })


# ── EMPLOYER: Send Appointment / Offer Letter ──
@login_required
def send_appointment_letter_view(request, app_id):
    application = get_object_or_404(Application, pk=app_id, job__employer=request.user)

    if application.status != 'hired':
        messages.error(request, 'You can only send appointment letters to hired candidates.')
        return redirect('applicants', pk=application.job.pk)

    existing = AppointmentLetter.objects.filter(application=application).first()

    if request.method == 'POST':
        form = AppointmentLetterForm(request.POST, instance=existing)
        if form.is_valid():
            letter = form.save(commit=False)
            letter.application = application
            letter.save()
            messages.success(request, f'Appointment letter sent to {application.applicant.username}!')
            return redirect('applicants', pk=application.job.pk)
    else:
        # Pre-fill with job info
        initial = {
            'job_title': application.job.title,
            'company_name': application.job.company_name,
            'salary_offered': application.job.salary,
            'offer_message': f"""Dear {application.applicant.get_full_name() or application.applicant.username},

We are delighted to offer you the position of {application.job.title} at {application.job.company_name}.

After careful consideration of your application and interview performance, we are confident that you will be a valuable addition to our team.

Please review the details below and confirm your acceptance at your earliest convenience.

We look forward to welcoming you to our team.

Warm regards,
{application.job.company_name} HR Team"""
        }
        form = AppointmentLetterForm(instance=existing, initial=initial if not existing else {})

    return render(request, 'send_appointment_letter.html', {
        'form': form,
        'application': application,
        'existing': existing,
    })


# ── SEEKER: View my interview schedule ──
@login_required
def my_interviews_view(request):
    interviews = Interview.objects.filter(
        application__applicant=request.user
    ).select_related('application__job').order_by('scheduled_date', 'scheduled_time')

    return render(request, 'my_interviews.html', {'interviews': interviews})


# ── SEEKER: View appointment / offer letter ──
@login_required
def my_appointment_letter_view(request, app_id):
    application = get_object_or_404(Application, pk=app_id, applicant=request.user)
    letter = get_object_or_404(AppointmentLetter, application=application)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'accept':
            letter.is_accepted = True
            letter.save()
            messages.success(request, '🎉 Congratulations! You have accepted the offer.')
        elif action == 'decline':
            letter.is_accepted = False
            letter.save()
            messages.info(request, 'You have declined the offer.')
        return redirect('my_appointment_letter', app_id=app_id)

    return render(request, 'appointment_letter.html', {
        'letter': letter,
        'application': application,
    })


# ── EMPLOYER: Send rejection / not selected notice ──
@login_required
def send_rejection_view(request, app_id):
    application = get_object_or_404(Application, pk=app_id, job__employer=request.user)

    # Only allow rejection for shortlisted (interview failed) or reviewed candidates
    if application.status not in ['shortlisted', 'reviewed', 'pending']:
        messages.error(request, 'Cannot send rejection for this application.')
        return redirect('applicants', pk=application.job.pk)

    existing = RejectionNotice.objects.filter(application=application).first()

    if request.method == 'POST':
        form = RejectionNoticeForm(request.POST, instance=existing)
        if form.is_valid():
            notice = form.save(commit=False)
            notice.application = application
            notice.save()
            # Mark application as rejected
            application.status = 'rejected'
            application.save()
            messages.success(request, f'Rejection notice sent to {application.applicant.username}.')
            return redirect('applicants', pk=application.job.pk)
    else:
        # Pre-select interview_failed if they were shortlisted
        initial = {}
        if application.status == 'shortlisted':
            initial = {'reason': 'interview_failed'}
        form = RejectionNoticeForm(instance=existing, initial=initial if not existing else {})

    return render(request, 'send_rejection.html', {
        'form': form,
        'application': application,
        'existing': existing,
    })


# ── SEEKER: View rejection notice ──
@login_required
def my_rejection_notice_view(request, app_id):
    application = get_object_or_404(Application, pk=app_id, applicant=request.user)
    notice = get_object_or_404(RejectionNotice, application=application)

    # Mark as read
    if not notice.is_read:
        notice.is_read = True
        notice.save()

    return render(request, 'rejection_notice.html', {
        'notice': notice,
        'application': application,
    })