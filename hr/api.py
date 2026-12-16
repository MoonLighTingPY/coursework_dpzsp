from rest_framework import serializers, viewsets
from rest_framework.decorators import api_view
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.response import Response
from rest_framework.routers import DefaultRouter

from .models import Document, Employee, Leave, Shift, Vacancy
from .reports import ReportService


class EmployeeSerializer(serializers.ModelSerializer):
    department = serializers.StringRelatedField()

    class Meta:
        model = Employee
        exclude = ['user']


class LeaveSerializer(serializers.ModelSerializer):
    class Meta:
        model = Leave
        fields = '__all__'
        read_only_fields = ['status', 'employee']

    def validate(self, attrs):
        Leave(**attrs).clean()
        return attrs


class ShiftSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shift
        fields = '__all__'


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = '__all__'


class VacancySerializer(serializers.ModelSerializer):
    department = serializers.StringRelatedField()

    class Meta:
        model = Vacancy
        fields = '__all__'


class EmployeeViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = EmployeeSerializer

    def get_queryset(self):
        people = Employee.objects.select_related('department')
        user = self.request.user
        return people if user.is_superuser else people.filter(user=user)


class PersonalRecords(viewsets.ReadOnlyModelViewSet):
    def get_queryset(self):
        records = self.serializer_class.Meta.model.objects.all()
        user = self.request.user
        return records if user.is_superuser else records.filter(employee__user=user)


class Requests(PersonalRecords):
    serializer_class = LeaveSerializer

    def create(self, request):
        if not hasattr(request.user, 'employee'):
            raise PermissionDenied('Employee profile required.')
        data = self.get_serializer(data=request.data)
        data.is_valid(raise_exception=True)
        data.save(employee=request.user.employee)
        return Response(data.data, status=201)


class Shifts(PersonalRecords):
    serializer_class = ShiftSerializer


class Documents(PersonalRecords):
    serializer_class = DocumentSerializer


class Vacancies(viewsets.ReadOnlyModelViewSet):
    serializer_class = VacancySerializer
    queryset = Vacancy.objects.filter(is_open=True).select_related('department')


@api_view(['GET'])
def report(request, name):
    if not request.user.is_superuser:
        raise PermissionDenied
    service = ReportService()
    if name not in service.strategies:
        raise NotFound
    return Response(service.run(name))


router = DefaultRouter()
for route, view in [('employees', EmployeeViewSet), ('requests', Requests), ('shifts', Shifts),
                    ('documents', Documents), ('vacancies', Vacancies)]:
    router.register(route, view, basename=route)