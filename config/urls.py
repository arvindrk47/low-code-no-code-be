from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include('apps.core.urls')),
    path('api/v1/', include('apps.users.urls')),
    path('api/v1/', include('apps.dashboards.urls')),
    path('api/v1/', include('apps.crm.urls')),
    path('api/v1/', include('apps.kb.urls')),
    path('api/v1/', include('apps.itsm.urls')),
    path('api/v1/', include('apps.workflows.urls')),
    path('api/v1/', include('apps.forms.urls')),
    path('api/v1/', include('apps.lms.urls')),
    path('api/v1/', include('apps.hr.urls')),
    path('api/v1/', include('apps.procurement.urls')),
]
