from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from apps.users.models import Organization, OrganizationMember
from .services import WorkflowService, WorkflowInstanceService
from .serializers import (
    WorkflowDefinitionListSerializer,
    WorkflowDefinitionDetailSerializer,
    WorkflowInstanceSerializer,
)


def _get_org(request):
    org_id = request.query_params.get('org') or request.data.get('organization')
    if not org_id:
        member = OrganizationMember.objects.filter(
            user=request.user, is_active=True
        ).select_related('organization').first()
        if not member:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('No active organization found.')
        return member.organization
    return get_object_or_404(Organization, id=org_id, is_active=True)


# ─── Workflow Definitions ─────────────────────────────────────────────────────

class WorkflowDefinitionListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filters = {
            'status': request.query_params.get('status'),
            'search': request.query_params.get('search'),
        }
        qs = WorkflowService.list(org, filters)
        return Response(WorkflowDefinitionListSerializer(qs, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = WorkflowDefinitionDetailSerializer(data=request.data)
        if s.is_valid():
            obj = WorkflowService.create(org, request.user, s.validated_data)
            return Response(WorkflowDefinitionDetailSerializer(obj).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class WorkflowDefinitionDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, workflow_id):
        org = _get_org(request)
        obj = WorkflowService.get(org, workflow_id)
        return Response(WorkflowDefinitionDetailSerializer(obj).data)

    def put(self, request, workflow_id):
        org = _get_org(request)
        s = WorkflowDefinitionDetailSerializer(data=request.data, partial=True)
        if s.is_valid():
            obj = WorkflowService.update(org, request.user, workflow_id, s.validated_data)
            return Response(WorkflowDefinitionDetailSerializer(obj).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, workflow_id):
        org = _get_org(request)
        WorkflowService.delete(org, request.user, workflow_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class WorkflowDefinitionActivateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, workflow_id):
        org = _get_org(request)
        obj = WorkflowService.activate(org, request.user, workflow_id)
        return Response(WorkflowDefinitionDetailSerializer(obj).data)


class WorkflowDefinitionDeactivateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, workflow_id):
        org = _get_org(request)
        obj = WorkflowService.deactivate(org, request.user, workflow_id)
        return Response(WorkflowDefinitionDetailSerializer(obj).data)


class WorkflowDefinitionCloneView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, workflow_id):
        org = _get_org(request)
        obj = WorkflowService.clone(org, request.user, workflow_id)
        return Response(WorkflowDefinitionDetailSerializer(obj).data, status=status.HTTP_201_CREATED)


# ─── Workflow Instances ───────────────────────────────────────────────────────

class WorkflowInstanceListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filters = {
            'status': request.query_params.get('status'),
            'definition': request.query_params.get('definition'),
        }
        qs = WorkflowInstanceService.list(org, filters)
        return Response(WorkflowInstanceSerializer(qs, many=True).data)


class WorkflowInstanceDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, instance_id):
        org = _get_org(request)
        obj = WorkflowInstanceService.get(org, instance_id)
        return Response(WorkflowInstanceSerializer(obj).data)


class WorkflowInstanceDecideView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, instance_id):
        org = _get_org(request)
        obj = WorkflowInstanceService.decide(org, request.user, instance_id, request.data)
        return Response(WorkflowInstanceSerializer(obj).data)
