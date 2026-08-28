from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from deliveries.views import DashboardView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('', DashboardView.as_view(), name='dashboard'),
    path('accounts/', include('accounts.urls')),
    path('deliveries/', include('deliveries.urls')),
    path('api/', include('deliveries.api_urls')),
]
