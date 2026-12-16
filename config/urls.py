from django.contrib import admin
from django.urls import include, path

from django.contrib.auth.views import LoginView, LogoutView

from hr import api, views

urlpatterns = [
	path('', views.home, name='home'),
	path('login/', LoginView.as_view(template_name='login.html')),
	path('logout/', LogoutView.as_view()),
	path('admin/', admin.site.urls),
	path('api/reports/<str:name>/', api.report),
	path('api/', include(api.router.urls)),
]