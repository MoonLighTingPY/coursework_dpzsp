from datetime import date, time

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.management import call_command, CommandError
from django.test import TestCase

from .models import Application, Department, Employee, Leave, Shift, Vacancy
from .reports import ReportService


class PortalTests(TestCase):
	@classmethod
	def setUpTestData(cls):
		call_command('demo')
		cls.anna = User.objects.get(username='anna')
		cls.admin = User.objects.get(username='admin')
		cls.other = Employee.objects.get(user__username='mark')
		cls.payload = {'kind': 'vacation', 'start': '2035-04-01', 'end': '2035-04-03'}

	def setUp(self):
		self.client.force_login(self.anna)

	def test_anonymous(self):
		self.client.logout()
		self.assertRedirects(self.client.get('/'), '/login/?next=/')
		self.assertIn(self.client.get('/api/employees/').status_code, [401, 403])

	def test_private_records(self):
		self.assertContains(self.client.get('/'), 'Anna Koval')
		self.assertNotContains(self.client.get('/'), 'Mark Lis')
		for route, record in [('employees', self.other), ('documents', self.other.document_set.first()),
							  ('requests', self.other.leave_set.first()), ('shifts', self.other.shift_set.first())]:
			self.assertEqual(self.client.get(f'/api/{route}/{record.pk}/').status_code, 404)
		self.assertEqual(self.client.get('/api/reports/payroll/').status_code, 403)
		self.assertEqual(len(self.client.get('/api/employees/').json()), 1)

	def test_cannot_choose_employee_or_approve(self):
		response = self.client.post('/api/requests/', {**self.payload, 'employee': self.other.pk,
														'status': 'approved'}, content_type='application/json')
		self.assertEqual(response.status_code, 201)
		self.assertEqual(response.json()['employee'], self.anna.employee.pk)
		self.assertEqual(response.json()['status'], 'pending')

	def test_review(self):
		self.assertRedirects(self.client.post('/', self.payload), '/')
		item = Leave.objects.first()
		self.client.force_login(self.admin)
		url = f'/admin/hr/leave/{item.pk}/change/'
		response = self.client.post(url, {**self.payload, 'employee': item.employee_id, 'status': 'approved'})
		self.assertEqual(response.status_code, 302)
		self.assertEqual(self.client.get('/api/reports/absences/').json()['total'], 23)
		self.assertContains(self.client.get('/'), 'Company overview')

	def test_invalid_range(self):
		data = {**self.payload, 'end': '2035-03-01'}
		self.assertEqual(self.client.post('/api/requests/', data).status_code, 400)
		self.assertContains(self.client.post('/', data), 'End date must not precede')

	def test_conflicting_approvals(self):
		item = Leave.objects.filter(status='approved').first()
		other = Leave(employee=item.employee, start=item.end, end=item.end, kind='trip', status='approved')
		with self.assertRaises(ValidationError):
			other.full_clean()

	def test_shift_hours(self):
		shift = Shift(employee=self.other, date=date(2035, 3, 4), start=time(18), end=time(9))
		with self.assertRaises(ValidationError):
			shift.full_clean()

	def test_closed_vacancy(self):
		Vacancy.objects.update(is_open=False)
		self.assertEqual(self.client.get('/api/vacancies/').json(), [])
		with self.assertRaises(ValidationError):
			Application(vacancy=Vacancy.objects.get(), name='Test', email='test@example.org').full_clean()

	def test_reports(self):
		Department.objects.create(name='Support')
		service = ReportService()
		self.assertEqual(service.run('headcount')['total'], 4)
		self.assertEqual(service.run('payroll')['total'], 193000)
		self.assertEqual(dict(service.run('payroll')['rows'])['Support'], 0)
		self.assertEqual(service.run('absences')['rows'], [('Vacation', 10), ('Sick leave', 10)])

	def test_demo_cannot_overwrite(self):
		with self.assertRaises(CommandError):
			call_command('demo')
