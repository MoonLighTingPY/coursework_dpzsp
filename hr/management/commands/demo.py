from datetime import timedelta, time

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.timezone import localdate

from hr.models import Application, Department, Document, Employee, Leave, Shift, Vacancy


class Command(BaseCommand):
    help = 'Populate an empty local database with sample HR records.'

    @transaction.atomic
    def handle(self, *args, **options):
        if User.objects.exists() or Department.objects.exists():
            raise CommandError('Demo requires an empty database. Existing data was not changed.')
        User.objects.create_superuser('admin', 'admin@example.org', 'demo-admin')
        today = localdate()
        for i, (name, role, dept, salary) in enumerate([
            ('Anna Koval', 'Product designer', 'Design', 48000),
            ('Mark Lis', 'Developer', 'Engineering', 62000),
            ('Sofia Bondar', 'QA engineer', 'Engineering', 45000),
            ('Ivan Duda', 'Recruiter', 'People', 38000),
        ]):
            login = name.split()[0].lower()
            user = User.objects.create_user(login, password='demo-staff')
            department, _ = Department.objects.get_or_create(name=dept)
            person = Employee.objects.create(user=user, full_name=name, department=department,
                position=role, monthly_salary=salary, email=f'{login}@example.org', phone=f'+38000000000{i}')
            for offset in range(-5, 6):
                day = today + timedelta(days=offset)
                if day.weekday() < 5:
                    Shift.objects.create(employee=person, date=day, start=time(9), end=time(18),
                                         attendance='present' if offset < 0 else 'planned')
            Document.objects.create(employee=person, kind='contract', number=f'HR-10{i}',
                issued=today-timedelta(days=90), text=f'{role}, full time. Monthly salary: {salary} UAH.')
            for kind, offset, status in [('vacation', -30, 'approved'), ('sick', -12, 'approved'),
                                         ('trip', 14, 'pending')]:
                start = today + timedelta(days=offset)
                Leave.objects.create(employee=person, kind=kind, start=start,
                                     end=start+timedelta(days=i), status=status)
        vacancy = Vacancy.objects.create(title='Illustrator', department=Department.objects.get(name='Design'),
                                         description='Create editorial illustrations for the product team.')
        Application.objects.create(vacancy=vacancy, name='Olena Kozak', email='olena@example.org', stage='interview')