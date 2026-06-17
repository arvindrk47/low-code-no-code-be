from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from django.db.models import Prefetch
from .models import Dashboard, DashboardWidget
from .serializers import (
    DashboardListSerializer, DashboardDetailSerializer,
    DashboardCreateSerializer, DashboardUpdateSerializer, DashboardSaveSerializer,
)
from .services import DashboardService


def _get_org(user):
    """
    Resolve the user's active organization in 1 query using select_related.
    Raises PermissionDenied if the user has no active org membership.
    """
    membership = (
        user.organization_memberships
        .filter(is_active=True)
        .select_related('organization')
        .first()
    )
    if not membership:
        raise PermissionDenied('No active organization found for this user.')
    return membership.organization


# ─── Dashboard List / Create ──────────────────────────────────────────────────

class DashboardListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request.user)
        dashboards = DashboardService.list_dashboards(org)
        return Response(DashboardListSerializer(dashboards, many=True).data)

    def post(self, request):
        org = _get_org(request.user)
        serializer = DashboardCreateSerializer(data=request.data)
        if serializer.is_valid():
            dashboard = DashboardService.create_dashboard(org, request.user, serializer.validated_data)
            return Response(DashboardListSerializer(dashboard).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── Dashboard Detail / Update / Delete ──────────────────────────────────────

class DashboardDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, dashboard_id):
        org = _get_org(request.user)
        dashboard = DashboardService.get_dashboard(dashboard_id, org)
        return Response(DashboardDetailSerializer(dashboard).data)

    def put(self, request, dashboard_id):
        org = _get_org(request.user)
        dashboard = get_object_or_404(Dashboard, pk=dashboard_id, organization=org)
        serializer = DashboardUpdateSerializer(data=request.data)
        if serializer.is_valid():
            dashboard = DashboardService.update_dashboard(dashboard, request.user, serializer.validated_data)
            return Response(DashboardListSerializer(dashboard).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, dashboard_id):
        org = _get_org(request.user)
        dashboard = get_object_or_404(Dashboard, pk=dashboard_id, organization=org)
        DashboardService.delete_dashboard(dashboard)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Bulk Save (replaces all widgets atomically) ─────────────────────────────

class DashboardSaveView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, dashboard_id):
        org = _get_org(request.user)
        dashboard = get_object_or_404(Dashboard, pk=dashboard_id, organization=org)
        serializer = DashboardSaveSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            dashboard = DashboardService.save_widgets(
                dashboard,
                request.user,
                name=data.get('name'),
                widgets_data=data['widgets'],
            )
            # Re-fetch with prefetched widgets for the response (2 queries)
            dashboard = DashboardService.get_dashboard(dashboard.pk, org)
            return Response(DashboardDetailSerializer(dashboard).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── Publish Toggle ───────────────────────────────────────────────────────────

class DashboardPublishView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, dashboard_id):
        org = _get_org(request.user)
        dashboard = get_object_or_404(Dashboard, pk=dashboard_id, organization=org)
        dashboard = DashboardService.toggle_publish(dashboard, request.user)
        return Response({'id': str(dashboard.pk), 'is_published': dashboard.is_published})


# ─── Duplicate ────────────────────────────────────────────────────────────────

class DashboardDuplicateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, dashboard_id):
        org = _get_org(request.user)
        # Prefetch widgets here so duplicate_dashboard doesn't trigger a second query
        dashboard = get_object_or_404(
            Dashboard.objects.prefetch_related(
                Prefetch('widgets', queryset=DashboardWidget.objects.order_by('position'))
            ),
            pk=dashboard_id,
            organization=org,
        )
        new_dashboard = DashboardService.duplicate_dashboard(dashboard, request.user)
        return Response(DashboardListSerializer(new_dashboard).data, status=status.HTTP_201_CREATED)
