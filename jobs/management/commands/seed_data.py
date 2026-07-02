from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from jobs.models import UserProfile, Category, JobListing


class Command(BaseCommand):
    help = 'Seed database with sample data'

    def handle(self, *args, **kwargs):
        # Categories
        cats = [
            ('Information Technology', 'it'), ('Marketing', 'marketing'),
            ('Design', 'design'), ('Finance', 'finance'),
            ('Healthcare', 'healthcare'), ('Engineering', 'engineering'),
        ]
        for name, slug in cats:
            Category.objects.get_or_create(name=name, slug=slug)
        self.stdout.write('Categories created.')

        # Employer user
        emp, created = User.objects.get_or_create(username='employer1')
        if created:
            emp.set_password('test1234')
            emp.email = 'employer@smarthire.com'
            emp.save()
        profile, _ = UserProfile.objects.get_or_create(user=emp)
        profile.role = 'employer'
        profile.save()

        # Seeker user
        sk, created = User.objects.get_or_create(username='seeker1')
        if created:
            sk.set_password('test1234')
            sk.email = 'seeker@smarthire.com'
            sk.save()
        sprofile, _ = UserProfile.objects.get_or_create(user=sk)
        sprofile.role = 'seeker'
        sprofile.save()

        it = Category.objects.get(slug='it')
        mkt = Category.objects.get(slug='marketing')

        jobs = [
            ('Software Developer', 'TCS', 'full_time', 'Mumbai, Pune', '₹6,00,000 - ₹9,00,000', it, 'Python, Django, React'),
            ('Web Developer', 'Accenture', 'full_time', 'Bangalore', '₹4,00,000 - ₹7,00,000', it, 'HTML, CSS, JavaScript'),
            ('Full Stack Developer', 'Wipro', 'full_time', 'Hyderabad', '₹7,00,000 - ₹12,00,000', it, 'Node.js, React, MongoDB'),
            ('Data Analyst', 'Infosys', 'full_time', 'Chennai', '₹5,00,000 - ₹8,00,000', it, 'Python, SQL, Power BI'),
            ('Digital Marketing Executive', 'HCL', 'part_time', 'Remote', '₹3,00,000 - ₹5,00,000', mkt, 'SEO, Social Media, Google Ads'),
            ('Python Developer Intern', 'Capgemini', 'internship', 'Pune', '₹15,000/month', it, 'Python, Flask, SQL'),
            ('UI/UX Designer', 'Deloitte', 'full_time', 'Mumbai', '₹5,00,000 - ₹9,00,000', Category.objects.get(slug='design'), 'Figma, Adobe XD, Sketch'),
            ('DevOps Engineer', 'IBM', 'remote', 'Remote', '₹8,00,000 - ₹14,00,000', it, 'Docker, Kubernetes, AWS'),
        ]
        for title, company, jtype, loc, salary, cat, skills in jobs:
            if not JobListing.objects.filter(title=title, company_name=company).exists():
                JobListing.objects.create(
                    title=title, employer=emp, company_name=company,
                    category=cat, job_type=jtype, location=loc, salary=salary,
                    description=f"We are looking for a talented {title} to join our team at {company}.\n\nYou will work on exciting projects with a great team.\n\nThis is a great opportunity for growth and learning.",
                    requirements="Bachelor's degree in relevant field.\n2+ years experience preferred.\nStrong communication skills.",
                    skills=skills
                )
        self.stdout.write(self.style.SUCCESS('Sample data seeded! Login: employer1/test1234 or seeker1/test1234'))
