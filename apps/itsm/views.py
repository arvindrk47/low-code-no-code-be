from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from apps.users.models import Organization, OrganizationMember
from .services import (
    CategoryService, SLAPolicyService, TicketService, TicketCommentService,
    TicketAttachmentService, ProblemService, ChangeService, ChangeApprovalService,
    ReleaseService, ServiceCatalogService, ServiceRequestService,
    AssetService, AssignmentRuleService,
)
from .serializers import (
    CategorySerializer, SLAPolicySerializer,
    TicketListSerializer, TicketDetailSerializer,
    TicketCommentSerializer, TicketAttachmentSerializer,
    ProblemListSerializer, ProblemDetailSerializer,
    ChangeListSerializer, ChangeDetailSerializer,
    ChangeApprovalSerializer,
    ReleaseListSerializer, ReleaseDetailSerializer,
    ServiceCatalogItemSerializer, ServiceRequestSerializer,
    AssetListSerializer, AssetDetailSerializer,
    AssignmentRuleSerializer,
)


def _get_org(request):
    org_id = request.query_params.get('org') or request.data.get('organization')
    if not org_id:
        member = OrganizationMember.objects.filter(user=request.user, is_active=True).select_related('organization').first()
        if not member:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('No active organization found.')
        return member.organization
    return get_object_or_404(Organization, id=org_id, is_active=True)


# ─── Categories ───────────────────────────────────────────────────────────────

class CategoryListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        data = CategoryService.list(org)
        return Response(CategorySerializer(data, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = CategorySerializer(data=request.data)
        if s.is_valid():
            obj = CategoryService.create(s.validated_data, request.user, org)
            return Response(CategorySerializer(obj).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class CategoryDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, category_id):
        org = _get_org(request)
        obj = CategoryService.get(category_id, org)
        return Response(CategorySerializer(obj).data)

    def patch(self, request, category_id):
        org = _get_org(request)
        obj = CategoryService.get(category_id, org)
        s = CategorySerializer(obj, data=request.data, partial=True)
        if s.is_valid():
            obj = CategoryService.update(obj, s.validated_data, request.user)
            return Response(CategorySerializer(obj).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, category_id):
        org = _get_org(request)
        obj = CategoryService.get(category_id, org)
        CategoryService.delete(obj)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── SLA Policies ─────────────────────────────────────────────────────────────

class SLAPolicyListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        data = SLAPolicyService.list(org)
        return Response(SLAPolicySerializer(data, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = SLAPolicySerializer(data=request.data)
        if s.is_valid():
            obj = SLAPolicyService.create(s.validated_data, request.user, org)
            return Response(SLAPolicySerializer(obj).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class SLAPolicyDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, policy_id):
        org = _get_org(request)
        obj = SLAPolicyService.get(policy_id, org)
        return Response(SLAPolicySerializer(obj).data)

    def patch(self, request, policy_id):
        org = _get_org(request)
        obj = SLAPolicyService.get(policy_id, org)
        s = SLAPolicySerializer(obj, data=request.data, partial=True)
        if s.is_valid():
            obj = SLAPolicyService.update(obj, s.validated_data, request.user)
            return Response(SLAPolicySerializer(obj).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── Tickets ──────────────────────────────────────────────────────────────────

class TicketListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filter_keys = ('status', 'priority', 'type', 'assignee', 'team', 'search', 'unassigned')
        filters = {k: v for k, v in request.query_params.items() if k in filter_keys}
        tickets = TicketService.list(org, filters)
        return Response(TicketListSerializer(tickets, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = TicketDetailSerializer(data=request.data)
        if s.is_valid():
            ticket = TicketService.create(s.validated_data, request.user, org)
            return Response(TicketDetailSerializer(ticket).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class TicketDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, ticket_id):
        org = _get_org(request)
        ticket = TicketService.get(ticket_id, org)
        return Response(TicketDetailSerializer(ticket).data)

    def patch(self, request, ticket_id):
        org = _get_org(request)
        ticket = TicketService.get(ticket_id, org)
        s = TicketDetailSerializer(ticket, data=request.data, partial=True)
        if s.is_valid():
            ticket = TicketService.update(ticket, s.validated_data, request.user)
            return Response(TicketDetailSerializer(ticket).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, ticket_id):
        org = _get_org(request)
        ticket = TicketService.get(ticket_id, org)
        TicketService.delete(ticket, request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MyTicketsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        tickets = TicketService.list_for_user(request.user, org)
        return Response(TicketListSerializer(tickets, many=True).data)


class MyQueueView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        tickets = TicketService.list_assigned_to(request.user, org)
        return Response(TicketListSerializer(tickets, many=True).data)


# ─── Ticket Comments ──────────────────────────────────────────────────────────

class TicketCommentListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, ticket_id):
        org = _get_org(request)
        ticket = TicketService.get(ticket_id, org)
        comments = TicketCommentService.list(ticket)
        return Response(TicketCommentSerializer(comments, many=True).data)

    def post(self, request, ticket_id):
        org = _get_org(request)
        ticket = TicketService.get(ticket_id, org)
        s = TicketCommentSerializer(data=request.data)
        if s.is_valid():
            comment = TicketCommentService.create(ticket, s.validated_data, request.user)
            return Response(TicketCommentSerializer(comment).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class TicketCommentDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, ticket_id, comment_id):
        org = _get_org(request)
        ticket = TicketService.get(ticket_id, org)
        s = TicketCommentSerializer(data=request.data, partial=True)
        if s.is_valid():
            comment = TicketCommentService.update(comment_id, ticket, s.validated_data, request.user)
            return Response(TicketCommentSerializer(comment).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, ticket_id, comment_id):
        org = _get_org(request)
        ticket = TicketService.get(ticket_id, org)
        TicketCommentService.delete(comment_id, ticket)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Ticket Attachments ───────────────────────────────────────────────────────

class TicketAttachmentListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, ticket_id):
        org = _get_org(request)
        ticket = TicketService.get(ticket_id, org)
        attachments = TicketAttachmentService.list(ticket)
        return Response(TicketAttachmentSerializer(attachments, many=True).data)

    def post(self, request, ticket_id):
        org = _get_org(request)
        ticket = TicketService.get(ticket_id, org)
        s = TicketAttachmentSerializer(data=request.data)
        if s.is_valid():
            attachment = TicketAttachmentService.create(ticket, s.validated_data, request.user)
            return Response(TicketAttachmentSerializer(attachment).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── Problems ─────────────────────────────────────────────────────────────────

class ProblemListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filter_keys = ('status', 'priority', 'search')
        filters = {k: v for k, v in request.query_params.items() if k in filter_keys}
        problems = ProblemService.list(org, filters)
        return Response(ProblemListSerializer(problems, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = ProblemDetailSerializer(data=request.data)
        if s.is_valid():
            problem = ProblemService.create(s.validated_data, request.user, org)
            return Response(ProblemDetailSerializer(problem).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class ProblemDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, problem_id):
        org = _get_org(request)
        problem = ProblemService.get(problem_id, org)
        return Response(ProblemDetailSerializer(problem).data)

    def patch(self, request, problem_id):
        org = _get_org(request)
        problem = ProblemService.get(problem_id, org)
        s = ProblemDetailSerializer(problem, data=request.data, partial=True)
        if s.is_valid():
            problem = ProblemService.update(problem, s.validated_data, request.user)
            return Response(ProblemDetailSerializer(problem).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, problem_id):
        org = _get_org(request)
        problem = ProblemService.get(problem_id, org)
        ProblemService.delete(problem, request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Changes ──────────────────────────────────────────────────────────────────

class ChangeListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filter_keys = ('status', 'type', 'search')
        filters = {k: v for k, v in request.query_params.items() if k in filter_keys}
        changes = ChangeService.list(org, filters)
        return Response(ChangeListSerializer(changes, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = ChangeDetailSerializer(data=request.data)
        if s.is_valid():
            change = ChangeService.create(s.validated_data, request.user, org)
            return Response(ChangeDetailSerializer(change).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class ChangeDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, change_id):
        org = _get_org(request)
        change = ChangeService.get(change_id, org)
        return Response(ChangeDetailSerializer(change).data)

    def patch(self, request, change_id):
        org = _get_org(request)
        change = ChangeService.get(change_id, org)
        s = ChangeDetailSerializer(change, data=request.data, partial=True)
        if s.is_valid():
            change = ChangeService.update(change, s.validated_data, request.user)
            return Response(ChangeDetailSerializer(change).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, change_id):
        org = _get_org(request)
        change = ChangeService.get(change_id, org)
        ChangeService.delete(change, request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ChangeApprovalListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, change_id):
        org = _get_org(request)
        change = ChangeService.get(change_id, org)
        approvals = ChangeApprovalService.list(change)
        return Response(ChangeApprovalSerializer(approvals, many=True).data)

    def post(self, request, change_id):
        org = _get_org(request)
        change = ChangeService.get(change_id, org)
        s = ChangeApprovalSerializer(data=request.data)
        if s.is_valid():
            approval = ChangeApprovalService.add(change, s.validated_data)
            return Response(ChangeApprovalSerializer(approval).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class ChangeApprovalDecideView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, change_id, approval_id):
        org = _get_org(request)
        change = ChangeService.get(change_id, org)
        decision = request.data.get('status')
        comment = request.data.get('comment', '')
        if decision not in ('approved', 'rejected'):
            return Response({'detail': 'status must be approved or rejected.'}, status=status.HTTP_400_BAD_REQUEST)
        approval = ChangeApprovalService.decide(approval_id, change, decision, comment, request.user)
        return Response(ChangeApprovalSerializer(approval).data)


# ─── Releases ─────────────────────────────────────────────────────────────────

class ReleaseListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filter_keys = ('status', 'search')
        filters = {k: v for k, v in request.query_params.items() if k in filter_keys}
        releases = ReleaseService.list(org, filters)
        return Response(ReleaseListSerializer(releases, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = ReleaseDetailSerializer(data=request.data)
        if s.is_valid():
            release = ReleaseService.create(s.validated_data, request.user, org)
            return Response(ReleaseDetailSerializer(release).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class ReleaseDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, release_id):
        org = _get_org(request)
        release = ReleaseService.get(release_id, org)
        return Response(ReleaseDetailSerializer(release).data)

    def patch(self, request, release_id):
        org = _get_org(request)
        release = ReleaseService.get(release_id, org)
        s = ReleaseDetailSerializer(release, data=request.data, partial=True)
        if s.is_valid():
            release = ReleaseService.update(release, s.validated_data, request.user)
            return Response(ReleaseDetailSerializer(release).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, release_id):
        org = _get_org(request)
        release = ReleaseService.get(release_id, org)
        ReleaseService.delete(release, request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Service Catalog ──────────────────────────────────────────────────────────

class ServiceCatalogListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filter_keys = ('category', 'search')
        filters = {k: v for k, v in request.query_params.items() if k in filter_keys}
        items = ServiceCatalogService.list(org, filters)
        return Response(ServiceCatalogItemSerializer(items, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = ServiceCatalogItemSerializer(data=request.data)
        if s.is_valid():
            item = ServiceCatalogService.create(s.validated_data, request.user, org)
            return Response(ServiceCatalogItemSerializer(item).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class ServiceCatalogDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, item_id):
        org = _get_org(request)
        item = ServiceCatalogService.get(item_id, org)
        return Response(ServiceCatalogItemSerializer(item).data)

    def patch(self, request, item_id):
        org = _get_org(request)
        item = ServiceCatalogService.get(item_id, org)
        s = ServiceCatalogItemSerializer(item, data=request.data, partial=True)
        if s.is_valid():
            item = ServiceCatalogService.update(item, s.validated_data, request.user)
            return Response(ServiceCatalogItemSerializer(item).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── Service Requests ─────────────────────────────────────────────────────────

class ServiceRequestListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filters = {}
        if request.query_params.get('requested_for'):
            filters['requested_for'] = request.query_params['requested_for']
        requests = ServiceRequestService.list(org, filters)
        return Response(ServiceRequestSerializer(requests, many=True).data)

    def post(self, request):
        org = _get_org(request)
        ticket_data = {
            'title': request.data.get('title', ''),
            'description': request.data.get('description', ''),
            'priority': request.data.get('priority', 'medium'),
        }
        sr_data = {
            'catalog_item_id': request.data.get('catalog_item'),
            'requested_for_id': request.data.get('requested_for'),
            'form_data': request.data.get('form_data', {}),
        }
        sr = ServiceRequestService.create(ticket_data, sr_data, request.user, org)
        return Response(ServiceRequestSerializer(sr).data, status=status.HTTP_201_CREATED)


class ServiceRequestDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, request_id):
        org = _get_org(request)
        sr = ServiceRequestService.get(request_id, org)
        return Response(ServiceRequestSerializer(sr).data)


# ─── Assets ───────────────────────────────────────────────────────────────────

class AssetListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filter_keys = ('type', 'status', 'assigned_to', 'search')
        filters = {k: v for k, v in request.query_params.items() if k in filter_keys}
        assets = AssetService.list(org, filters)
        return Response(AssetListSerializer(assets, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = AssetDetailSerializer(data=request.data)
        if s.is_valid():
            asset = AssetService.create(s.validated_data, request.user, org)
            return Response(AssetDetailSerializer(asset).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class AssetDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, asset_id):
        org = _get_org(request)
        asset = AssetService.get(asset_id, org)
        return Response(AssetDetailSerializer(asset).data)

    def patch(self, request, asset_id):
        org = _get_org(request)
        asset = AssetService.get(asset_id, org)
        s = AssetDetailSerializer(asset, data=request.data, partial=True)
        if s.is_valid():
            asset = AssetService.update(asset, s.validated_data, request.user)
            return Response(AssetDetailSerializer(asset).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, asset_id):
        org = _get_org(request)
        asset = AssetService.get(asset_id, org)
        AssetService.delete(asset, request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Assignment Rules ─────────────────────────────────────────────────────────

class AssignmentRuleListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        rules = AssignmentRuleService.list(org)
        return Response(AssignmentRuleSerializer(rules, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = AssignmentRuleSerializer(data=request.data)
        if s.is_valid():
            rule = AssignmentRuleService.create(s.validated_data, request.user, org)
            return Response(AssignmentRuleSerializer(rule).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class AssignmentRuleDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, rule_id):
        org = _get_org(request)
        rule = AssignmentRuleService.get(rule_id, org)
        return Response(AssignmentRuleSerializer(rule).data)

    def patch(self, request, rule_id):
        org = _get_org(request)
        rule = AssignmentRuleService.get(rule_id, org)
        s = AssignmentRuleSerializer(rule, data=request.data, partial=True)
        if s.is_valid():
            rule = AssignmentRuleService.update(rule, s.validated_data)
            return Response(AssignmentRuleSerializer(rule).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, rule_id):
        org = _get_org(request)
        rule = AssignmentRuleService.get(rule_id, org)
        AssignmentRuleService.delete(rule)
        return Response(status=status.HTTP_204_NO_CONTENT)
