from django.urls import path
from .views import (
    DashboardListView,
    DashboardDetailView,
    DashboardSaveView,
    DashboardPublishView,
    DashboardDuplicateView,
)

urlpatterns = [
    path('dashboards/', DashboardListView.as_view(), name='dashboard-list'),
    path('dashboards/<uuid:dashboard_id>/', DashboardDetailView.as_view(), name='dashboard-detail'),
    path('dashboards/<uuid:dashboard_id>/save/', DashboardSaveView.as_view(), name='dashboard-save'),
    path('dashboards/<uuid:dashboard_id>/publish/', DashboardPublishView.as_view(), name='dashboard-publish'),
    path('dashboards/<uuid:dashboard_id>/duplicate/', DashboardDuplicateView.as_view(), name='dashboard-duplicate'),
]
