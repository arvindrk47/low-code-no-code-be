from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from apps.users.models import Organization, OrganizationMember
from .services import HRLeaveTypeService, HRLeaveRequestService, HRExpenseClaimService, HRCaseService
from .serializers import (
    HRLeaveTypeSerializer, HRLeaveRequestSerializer,
    HRExpenseClaimSerializer, HRCaseSerializer,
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


# ─── Leave Types ──────────────────────────────────────────────────────────────

class LeaveTypeListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        data = HRLeaveTypeService.list(org)
        return Response(HRLeaveTypeSerializer(data, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = HRLeaveTypeSerializer(data=request.data)
        if s.is_valid():
            obj = HRLeaveTypeService.create(s.validated_data, org)
            return Response(HRLeaveTypeSerializer(obj).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── Leave Requests ───────────────────────────────────────────────────────────

class LeaveRequestListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filters = {k: v for k, v in request.query_params.items() if k in ('status', 'user')}
        data = HRLeaveRequestService.list(org, filters)
        return Response(HRLeaveRequestSerializer(data, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = HRLeaveRequestSerializer(data=request.data)
        if s.is_valid():
            obj = HRLeaveRequestService.create(dict(s.validated_data), request.user, org)
            return Response(HRLeaveRequestSerializer(obj).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class MyLeaveRequestsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        data = HRLeaveRequestService.my_requests(org, request.user)
        return Response(HRLeaveRequestSerializer(data, many=True).data)


class LeaveRequestDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        org = _get_org(request)
        obj = HRLeaveRequestService.get(pk, org)
        return Response(HRLeaveRequestSerializer(obj).data)

    def patch(self, request, pk):
        org = _get_org(request)
        obj = HRLeaveRequestService.get(pk, org)
        s = HRLeaveRequestSerializer(obj, data=request.data, partial=True)
        if s.is_valid():
            obj = HRLeaveRequestService.update(obj, s.validated_data)
            return Response(HRLeaveRequestSerializer(obj).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class LeaveApproveView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        org = _get_org(request)
        leave = HRLeaveRequestService.get(pk, org)
        comment = request.data.get('comment', '')
        obj = HRLeaveRequestService.approve(leave, request.user, comment)
        return Response(HRLeaveRequestSerializer(obj).data)


class LeaveRejectView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        org = _get_org(request)
        leave = HRLeaveRequestService.get(pk, org)
        comment = request.data.get('comment', '')
        obj = HRLeaveRequestService.reject(leave, request.user, comment)
        return Response(HRLeaveRequestSerializer(obj).data)


class LeaveCancelView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        org = _get_org(request)
        leave = HRLeaveRequestService.get(pk, org)
        obj = HRLeaveRequestService.cancel(leave)
        return Response(HRLeaveRequestSerializer(obj).data)


# ─── Expense Claims ───────────────────────────────────────────────────────────

class ExpenseClaimListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filters = {k: v for k, v in request.query_params.items() if k in ('status', 'user')}
        data = HRExpenseClaimService.list(org, filters)
        return Response(HRExpenseClaimSerializer(data, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = HRExpenseClaimSerializer(data=request.data)
        if s.is_valid():
            obj = HRExpenseClaimService.create(dict(s.validated_data), request.user, org)
            return Response(HRExpenseClaimSerializer(obj).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class MyExpenseClaimsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        data = HRExpenseClaimService.my_claims(org, request.user)
        return Response(HRExpenseClaimSerializer(data, many=True).data)


class ExpenseClaimDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        org = _get_org(request)
        obj = HRExpenseClaimService.get(pk, org)
        return Response(HRExpenseClaimSerializer(obj).data)

    def patch(self, request, pk):
        org = _get_org(request)
        obj = HRExpenseClaimService.get(pk, org)
        s = HRExpenseClaimSerializer(obj, data=request.data, partial=True)
        if s.is_valid():
            obj = HRExpenseClaimService.update(obj, s.validated_data)
            return Response(HRExpenseClaimSerializer(obj).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        org = _get_org(request)
        obj = HRExpenseClaimService.get(pk, org)
        HRExpenseClaimService.delete(obj)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ExpenseSubmitView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        org = _get_org(request)
        claim = HRExpenseClaimService.get(pk, org)
        obj = HRExpenseClaimService.submit(claim)
        return Response(HRExpenseClaimSerializer(obj).data)


class ExpenseApproveView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        org = _get_org(request)
        claim = HRExpenseClaimService.get(pk, org)
        obj = HRExpenseClaimService.approve(claim, request.user)
        return Response(HRExpenseClaimSerializer(obj).data)


class ExpenseRejectView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        org = _get_org(request)
        claim = HRExpenseClaimService.get(pk, org)
        notes = request.data.get('notes', '')
        obj = HRExpenseClaimService.reject(claim, request.user, notes)
        return Response(HRExpenseClaimSerializer(obj).data)


# ─── HR Cases ─────────────────────────────────────────────────────────────────

class HRCaseListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filters = {k: v for k, v in request.query_params.items() if k in ('status', 'type')}
        data = HRCaseService.list(org, filters)
        return Response(HRCaseSerializer(data, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = HRCaseSerializer(data=request.data)
        if s.is_valid():
            obj = HRCaseService.create(dict(s.validated_data), request.user, org)
            return Response(HRCaseSerializer(obj).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class HRCaseDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        org = _get_org(request)
        obj = HRCaseService.get(pk, org)
        return Response(HRCaseSerializer(obj).data)

    def patch(self, request, pk):
        org = _get_org(request)
        obj = HRCaseService.get(pk, org)
        s = HRCaseSerializer(obj, data=request.data, partial=True)
        if s.is_valid():
            obj = HRCaseService.update(obj, s.validated_data)
            return Response(HRCaseSerializer(obj).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        org = _get_org(request)
        obj = HRCaseService.get(pk, org)
        HRCaseService.delete(obj)
        return Response(status=status.HTTP_204_NO_CONTENT)


class HRCaseResolveView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        org = _get_org(request)
        case = HRCaseService.get(pk, org)
        resolution = request.data.get('resolution', '')
        obj = HRCaseService.resolve(case, resolution)
        return Response(HRCaseSerializer(obj).data)


class HRCaseCloseView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        org = _get_org(request)
        case = HRCaseService.get(pk, org)
        obj = HRCaseService.close(case)
        return Response(HRCaseSerializer(obj).data)
