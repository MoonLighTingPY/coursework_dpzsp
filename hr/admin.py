from django.contrib import admin

from .models import Application, Department, Document, Employee, Leave, Shift, Vacancy

admin.site.site_header = 'Roster / HR'
admin.site.register(Department)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
	list_display = ('full_name', 'position', 'department', 'email', 'phone', 'monthly_salary')
	list_filter = ('department',)
	search_fields = ('full_name', 'email')


@admin.register(Leave)
class LeaveAdmin(admin.ModelAdmin):
	list_display = ('employee', 'kind', 'start', 'end', 'status')
	list_filter = ('status', 'kind', 'employee')


@admin.register(Shift)
class ShiftAdmin(admin.ModelAdmin):
	list_display = ('employee', 'date', 'start', 'end', 'attendance')
	list_editable = ('attendance',)
	list_filter = ('date', 'employee')


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
	list_display = ('number', 'kind', 'employee', 'issued')
	list_filter = ('kind', 'employee')


@admin.register(Vacancy)
class VacancyAdmin(admin.ModelAdmin):
	list_display = ('title', 'department', 'is_open')
	list_filter = ('is_open', 'department')


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
	list_display = ('name', 'email', 'vacancy', 'stage')
	list_filter = ('stage', 'vacancy')
	list_editable = ('stage',)
