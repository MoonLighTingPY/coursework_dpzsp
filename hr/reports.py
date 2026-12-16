from collections import Counter

from django.db.models import Count, Sum

from .models import Department, Leave


class DepartmentReport:
    def build(self):
        rows = []
        total = 0
        for department in Department.objects.annotate(value=self.metric()).order_by('name'):
            rows.append((department.name, department.value))
            total += department.value
        return {'title': self.title, 'rows': rows, 'total': total}

    def metric(self):
        raise NotImplementedError


class Headcount(DepartmentReport):
    title = 'Employees'

    def metric(self):
        return Count('employee')


class Payroll(DepartmentReport):
    title = 'Monthly payroll · UAH'

    def metric(self):
        return Sum('employee__monthly_salary', default=0)


class Absences:
    def build(self):
        days = Counter()
        for leave in Leave.objects.filter(status=Leave.Status.APPROVED).exclude(kind=Leave.Kind.TRIP):
            days[leave.kind] += (leave.end - leave.start).days + 1
        return {'title': 'Approved days · all dates', 'total': sum(days.values()),
                'rows': [(kind.label, days[kind]) for kind in (Leave.Kind.VACATION, Leave.Kind.SICK)]}


class ReportService:
    strategies = {'headcount': Headcount(), 'payroll': Payroll(), 'absences': Absences()}

    def run(self, name):
        return self.strategies[name].build()