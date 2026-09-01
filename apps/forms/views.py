from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404

from apps.users.models import Organization, OrganizationMember
from .services import FormDefinitionService, FormSubmissionService
from .serializers import (
    FormDefinitionListSerializer, FormDefinitionDetailSerializer,
    FormSubmissionSerializer, PublicFormSerializer,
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


def _get_org_from_params(request):
    org_id = request.query_params.get('org')
    if not org_id:
        return None
    return get_object_or_404(Organization, id=org_id, is_active=True)


# ─── Form Definitions ─────────────────────────────────────────────────────────

class FormDefinitionListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filters = {k: request.query_params.get(k) for k in ['status', 'search'] if request.query_params.get(k)}
        forms = FormDefinitionService.list(org, filters)
        return Response(FormDefinitionListSerializer(forms, many=True).data)

    def post(self, request):
        org = _get_org(request)
        form = FormDefinitionService.create(org, request.user, request.data)
        return Response(FormDefinitionDetailSerializer(form).data, status=status.HTTP_201_CREATED)


class FormDefinitionDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, form_id):
        org = _get_org(request)
        form = FormDefinitionService.get(org, form_id)
        return Response(FormDefinitionDetailSerializer(form).data)

    def put(self, request, form_id):
        org = _get_org(request)
        form = FormDefinitionService.update(org, request.user, form_id, request.data)
        return Response(FormDefinitionDetailSerializer(form).data)

    def delete(self, request, form_id):
        org = _get_org(request)
        FormDefinitionService.delete(org, request.user, form_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class FormPublishView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, form_id):
        org = _get_org(request)
        form = FormDefinitionService.publish(org, request.user, form_id)
        return Response(FormDefinitionDetailSerializer(form).data)


# ─── Form Submissions ─────────────────────────────────────────────────────────

class FormSubmissionListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, form_id):
        org = _get_org(request)
        filters = {k: request.query_params.get(k) for k in ['status'] if request.query_params.get(k)}
        submissions = FormSubmissionService.list(form_id, org, filters)
        return Response(FormSubmissionSerializer(submissions, many=True).data)

    def post(self, request, form_id):
        org = _get_org(request)
        form = FormDefinitionService.get(org, form_id)
        submission = FormSubmissionService.create(
            form=form,
            data=request.data.get('data', {}),
            user=request.user,
            ip=request.META.get('REMOTE_ADDR'),
        )
        return Response(FormSubmissionSerializer(submission).data, status=status.HTTP_201_CREATED)


# ─── Public Endpoints (no auth) ───────────────────────────────────────────────

class PublicFormView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, slug):
        org = _get_org_from_params(request)
        if org is None:
            return Response({'error': 'org query parameter is required'}, status=status.HTTP_400_BAD_REQUEST)
        form = FormDefinitionService.get_by_slug(org, slug)
        return Response(PublicFormSerializer(form).data)


class PublicFormSubmitView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, slug):
        org = _get_org_from_params(request)
        if org is None:
            return Response({'error': 'org query parameter is required'}, status=status.HTTP_400_BAD_REQUEST)
        form = FormDefinitionService.get_by_slug(org, slug)
        user = request.user if request.user.is_authenticated else None
        submission = FormSubmissionService.create(
            form=form,
            data=request.data.get('data', request.data),
            user=user,
            ip=request.META.get('REMOTE_ADDR'),
        )
        return Response(FormSubmissionSerializer(submission).data, status=status.HTTP_201_CREATED)
