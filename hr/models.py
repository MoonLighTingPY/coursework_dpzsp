from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Department(models.Model):
	name = models.CharField(max_length=100, unique=True)

	def __str__(self):
		return self.name


class Employee(models.Model):
	user = models.OneToOneField(User, on_delete=models.PROTECT)
	full_name = models.CharField(max_length=160)
	department = models.ForeignKey(Department, on_delete=models.PROTECT)
	position = models.CharField(max_length=100)
	email = models.EmailField(unique=True)
	phone = models.CharField(max_length=30)
	monthly_salary = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])

	def __str__(self):
		return self.full_name


class EmployeeRecord(models.Model):
	employee = models.ForeignKey(Employee, on_delete=models.PROTECT)

	class Meta:
		abstract = True

	def __str__(self):
		return f'{self.employee} · {self._meta.verbose_name} #{self.pk}'


class Leave(EmployeeRecord):
	class Kind(models.TextChoices):
		VACATION = 'vacation', 'Vacation'
		SICK = 'sick', 'Sick leave'
		TRIP = 'trip', 'Business trip'

	class Status(models.TextChoices):
		PENDING = 'pending', 'Pending'
		APPROVED = 'approved', 'Approved'
		REJECTED = 'rejected', 'Rejected'

	kind = models.CharField(max_length=12, choices=Kind)
	start = models.DateField()
	end = models.DateField()
	status = models.CharField(max_length=12, choices=Status, default=Status.PENDING)

	class Meta:
		ordering = ['-pk']
		verbose_name = 'leave request'

	def clean(self):
		if not (self.start and self.end and self.employee_id):
			return
		if self.end < self.start:
			raise ValidationError('End date must not precede start date.')
		if self.status == self.Status.APPROVED:
			conflicts = Leave.objects.filter(employee_id=self.employee_id, status=self.Status.APPROVED,
											 start__lte=self.end, end__gte=self.start)
			if conflicts.exclude(pk=self.pk).exists():
				raise ValidationError('Overlaps an approved request.')


class Shift(EmployeeRecord):
	date = models.DateField()
	start = models.TimeField()
	end = models.TimeField()
	attendance = models.CharField(max_length=12, default='planned', choices=[
		('planned', 'Planned'), ('present', 'Present'), ('absent', 'Absent')])

	class Meta:
		unique_together = [('employee', 'date')]
		ordering = ['-date']

	def clean(self):
		if self.start and self.end and self.start >= self.end:
			raise ValidationError('Shift must end later on the same day.')


class Document(EmployeeRecord):
	kind = models.CharField(max_length=10, choices=[('contract', 'Contract'), ('order', 'Order')])
	number = models.CharField(max_length=40, unique=True)
	issued = models.DateField()
	text = models.TextField()


class Vacancy(models.Model):
	title = models.CharField(max_length=120)
	department = models.ForeignKey(Department, on_delete=models.PROTECT)
	description = models.TextField()
	is_open = models.BooleanField(default=True)

	class Meta:
		verbose_name_plural = 'vacancies'

	def __str__(self):
		return self.title


class Application(models.Model):
	vacancy = models.ForeignKey(Vacancy, on_delete=models.PROTECT)
	name = models.CharField(max_length=160)
	email = models.EmailField()
	notes = models.TextField(blank=True)
	stage = models.CharField(max_length=16, default='new', choices=[
		('new', 'New'), ('interview', 'Interview'), ('offer', 'Offer'),
		('hired', 'Hired'), ('rejected', 'Rejected')])

	class Meta:
		unique_together = [('vacancy', 'email')]

	def clean(self):
		if self._state.adding and self.vacancy_id and not self.vacancy.is_open:
			raise ValidationError('Vacancy is closed.')
