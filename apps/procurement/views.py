from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from apps.users.models import Organization, OrganizationMember
from .services import VendorService, PurchaseRequisitionService, PurchaseOrderService, BudgetService
from .serializers import (
    VendorSerializer, PurchaseRequisitionSerializer,
    PurchaseOrderSerializer, BudgetSerializer,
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


# ─── Vendors ──────────────────────────────────────────────────────────────────

class VendorListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filters = {k: v for k, v in request.query_params.items() if k in ('status', 'category', 'search')}
        data = VendorService.list(org, filters)
        return Response(VendorSerializer(data, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = VendorSerializer(data=request.data)
        if s.is_valid():
            obj = VendorService.create(s.validated_data, request.user, org)
            return Response(VendorSerializer(obj).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class VendorDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        org = _get_org(request)
        obj = VendorService.get(pk, org)
        return Response(VendorSerializer(obj).data)

    def put(self, request, pk):
        org = _get_org(request)
        obj = VendorService.get(pk, org)
        s = VendorSerializer(obj, data=request.data, partial=True)
        if s.is_valid():
            obj = VendorService.update(obj, s.validated_data)
            return Response(VendorSerializer(obj).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        org = _get_org(request)
        obj = VendorService.get(pk, org)
        VendorService.delete(obj)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Purchase Requisitions ────────────────────────────────────────────────────

class PurchaseRequisitionListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filters = {k: v for k, v in request.query_params.items() if k in ('status', 'user')}
        data = PurchaseRequisitionService.list(org, filters)
        return Response(PurchaseRequisitionSerializer(data, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = PurchaseRequisitionSerializer(data=request.data)
        if s.is_valid():
            obj = PurchaseRequisitionService.create(dict(s.validated_data), request.user, org)
            return Response(PurchaseRequisitionSerializer(obj).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class PurchaseRequisitionDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        org = _get_org(request)
        obj = PurchaseRequisitionService.get(pk, org)
        return Response(PurchaseRequisitionSerializer(obj).data)

    def put(self, request, pk):
        org = _get_org(request)
        obj = PurchaseRequisitionService.get(pk, org)
        s = PurchaseRequisitionSerializer(obj, data=request.data, partial=True)
        if s.is_valid():
            obj = PurchaseRequisitionService.update(obj, s.validated_data)
            return Response(PurchaseRequisitionSerializer(obj).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        org = _get_org(request)
        obj = PurchaseRequisitionService.get(pk, org)
        PurchaseRequisitionService.delete(obj)
        return Response(status=status.HTTP_204_NO_CONTENT)


class PRSubmitView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        org = _get_org(request)
        pr = PurchaseRequisitionService.get(pk, org)
        obj = PurchaseRequisitionService.submit(pr)
        return Response(PurchaseRequisitionSerializer(obj).data)


class PRApproveView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        org = _get_org(request)
        pr = PurchaseRequisitionService.get(pk, org)
        obj = PurchaseRequisitionService.approve(pr, request.user)
        return Response(PurchaseRequisitionSerializer(obj).data)


class PRRejectView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        org = _get_org(request)
        pr = PurchaseRequisitionService.get(pk, org)
        obj = PurchaseRequisitionService.reject(pr, request.user)
        return Response(PurchaseRequisitionSerializer(obj).data)


# ─── Purchase Orders ──────────────────────────────────────────────────────────

class PurchaseOrderListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filters = {k: v for k, v in request.query_params.items() if k in ('status',)}
        data = PurchaseOrderService.list(org, filters)
        return Response(PurchaseOrderSerializer(data, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = PurchaseOrderSerializer(data=request.data)
        if s.is_valid():
            obj = PurchaseOrderService.create(dict(s.validated_data), request.user, org)
            return Response(PurchaseOrderSerializer(obj).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class PurchaseOrderDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        org = _get_org(request)
        obj = PurchaseOrderService.get(pk, org)
        return Response(PurchaseOrderSerializer(obj).data)

    def put(self, request, pk):
        org = _get_org(request)
        obj = PurchaseOrderService.get(pk, org)
        s = PurchaseOrderSerializer(obj, data=request.data, partial=True)
        if s.is_valid():
            obj = PurchaseOrderService.update(obj, s.validated_data)
            return Response(PurchaseOrderSerializer(obj).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        org = _get_org(request)
        obj = PurchaseOrderService.get(pk, org)
        PurchaseOrderService.delete(obj)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Budgets ──────────────────────────────────────────────────────────────────

class BudgetListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filters = {k: v for k, v in request.query_params.items() if k in ('fiscal_year', 'department')}
        data = BudgetService.list(org, filters)
        return Response(BudgetSerializer(data, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = BudgetSerializer(data=request.data)
        if s.is_valid():
            obj = BudgetService.create(s.validated_data, request.user, org)
            return Response(BudgetSerializer(obj).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class BudgetDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        org = _get_org(request)
        obj = BudgetService.get(pk, org)
        return Response(BudgetSerializer(obj).data)

    def put(self, request, pk):
        org = _get_org(request)
        obj = BudgetService.get(pk, org)
        s = BudgetSerializer(obj, data=request.data, partial=True)
        if s.is_valid():
            obj = BudgetService.update(obj, s.validated_data)
            return Response(BudgetSerializer(obj).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)
