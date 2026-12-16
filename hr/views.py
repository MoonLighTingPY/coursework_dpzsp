from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.timezone import localdate

from .forms import RequestForm
from .models import Leave, Vacancy
from .reports import ReportService


@login_required
def home(request):
	if request.user.is_superuser:
		service = ReportService()
		return render(request, 'overview.html', {
			'reports': [service.run(key) for key in service.strategies],
			'pending': Leave.objects.filter(status='pending').select_related('employee'),
		})
	person = getattr(request.user, 'employee', None)
	if not person:
		return render(request, 'profile.html', status=403)
	form = RequestForm(request.POST if request.method == 'POST' else None,
					   instance=Leave(employee=person))
	if request.method == 'POST' and form.is_valid():
		form.save()
		messages.success(request, 'Request submitted for review.')
		return redirect('home')
	return render(request, 'profile.html', {
		'person': person, 'form': form, 'today': localdate(),
		'shifts': person.shift_set.order_by('date'),
		'vacancies': Vacancy.objects.filter(is_open=True).select_related('department'),
	})
