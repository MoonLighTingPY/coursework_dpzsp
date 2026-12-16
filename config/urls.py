from django.contrib import admin
from django.urls import include, path

from hr import api

urlpatterns = [
	path('admin/', admin.site.urls),
	path('api/reports/<str:name>/', api.report),
	path('api/', include(api.router.urls)),
]