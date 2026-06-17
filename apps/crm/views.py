from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from apps.users.models import Organization, OrganizationMember
from .services import (
    AccountService, ContactService, LeadService, DealService,
    PipelineService, ActivityService, ProductService, QuoteService,
    CRMDashboardService,
)
from .serializers import (
    AccountSerializer, ContactSerializer, LeadSerializer, DealSerializer,
    PipelineSerializer, PipelineStageSerializer, ActivitySerializer,
    ProductSerializer, QuoteSerializer, QuoteLineItemSerializer,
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


# ─── Dashboard ────────────────────────────────────────────────────────────────

class CRMDashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        stats = CRMDashboardService.get_stats(org, request.user)
        return Response(stats)


# ─── Accounts ─────────────────────────────────────────────────────────────────

class AccountListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        accounts = AccountService.list(org, request.user)
        return Response(AccountSerializer(accounts, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = AccountSerializer(data=request.data)
        if s.is_valid():
            account = AccountService.create(s.validated_data, request.user, org)
            return Response(AccountSerializer(account).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class AccountDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, account_id):
        org = _get_org(request)
        account = AccountService.get(account_id, org)
        return Response(AccountSerializer(account).data)

    def patch(self, request, account_id):
        org = _get_org(request)
        account = AccountService.get(account_id, org)
        s = AccountSerializer(account, data=request.data, partial=True)
        if s.is_valid():
            account = AccountService.update(account, s.validated_data, request.user, org)
            return Response(AccountSerializer(account).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, account_id):
        org = _get_org(request)
        account = AccountService.get(account_id, org)
        AccountService.delete(account, request.user, org)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Contacts ─────────────────────────────────────────────────────────────────

class ContactListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        contacts = ContactService.list(org, request.user)
        return Response(ContactSerializer(contacts, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = ContactSerializer(data=request.data)
        if s.is_valid():
            contact = ContactService.create(s.validated_data, request.user, org)
            return Response(ContactSerializer(contact).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class ContactDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, contact_id):
        org = _get_org(request)
        contact = ContactService.get(contact_id, org)
        return Response(ContactSerializer(contact).data)

    def patch(self, request, contact_id):
        org = _get_org(request)
        contact = ContactService.get(contact_id, org)
        s = ContactSerializer(contact, data=request.data, partial=True)
        if s.is_valid():
            contact = ContactService.update(contact, s.validated_data, request.user, org)
            return Response(ContactSerializer(contact).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, contact_id):
        org = _get_org(request)
        contact = ContactService.get(contact_id, org)
        ContactService.delete(contact, request.user, org)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Leads ────────────────────────────────────────────────────────────────────

class LeadListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        leads = LeadService.list(org, request.user)
        return Response(LeadSerializer(leads, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = LeadSerializer(data=request.data)
        if s.is_valid():
            lead = LeadService.create(s.validated_data, request.user, org)
            return Response(LeadSerializer(lead).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class LeadDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, lead_id):
        org = _get_org(request)
        lead = LeadService.get(lead_id, org)
        return Response(LeadSerializer(lead).data)

    def patch(self, request, lead_id):
        org = _get_org(request)
        lead = LeadService.get(lead_id, org)
        s = LeadSerializer(lead, data=request.data, partial=True)
        if s.is_valid():
            lead = LeadService.update(lead, s.validated_data, request.user, org)
            return Response(LeadSerializer(lead).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, lead_id):
        org = _get_org(request)
        lead = LeadService.get(lead_id, org)
        LeadService.delete(lead, request.user, org)
        return Response(status=status.HTTP_204_NO_CONTENT)


class LeadConvertView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lead_id):
        org = _get_org(request)
        lead = LeadService.get(lead_id, org)
        result = LeadService.convert(lead, request.user, org, request.data.get('deal'))
        return Response({
            'lead': LeadSerializer(result['lead']).data,
            'contact': ContactSerializer(result['contact']).data,
            'deal': DealSerializer(result['deal']).data if result['deal'] else None,
        })


# ─── Deals ────────────────────────────────────────────────────────────────────

class DealListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        deals = DealService.list(org, request.user)
        return Response(DealSerializer(deals, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = DealSerializer(data=request.data)
        if s.is_valid():
            deal = DealService.create(s.validated_data, request.user, org)
            return Response(DealSerializer(deal).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class DealDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, deal_id):
        org = _get_org(request)
        deal = DealService.get(deal_id, org)
        return Response(DealSerializer(deal).data)

    def patch(self, request, deal_id):
        org = _get_org(request)
        deal = DealService.get(deal_id, org)
        s = DealSerializer(deal, data=request.data, partial=True)
        if s.is_valid():
            deal = DealService.update(deal, s.validated_data, request.user, org)
            return Response(DealSerializer(deal).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, deal_id):
        org = _get_org(request)
        deal = DealService.get(deal_id, org)
        DealService.delete(deal, request.user, org)
        return Response(status=status.HTTP_204_NO_CONTENT)


class DealMoveStageView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, deal_id):
        org = _get_org(request)
        deal = DealService.get(deal_id, org)
        stage_id = request.data.get('stage_id')
        if not stage_id:
            return Response({'detail': 'stage_id is required.'}, status=status.HTTP_400_BAD_REQUEST)
        deal = DealService.move_stage(deal, stage_id, request.user, org)
        return Response(DealSerializer(deal).data)


# ─── Pipelines ────────────────────────────────────────────────────────────────

class PipelineListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        pipelines = PipelineService.list(org)
        return Response(PipelineSerializer(pipelines, many=True).data)

    def post(self, request):
        org = _get_org(request)
        pipeline = PipelineService.create(dict(request.data), org)
        return Response(PipelineSerializer(pipeline).data, status=status.HTTP_201_CREATED)


class PipelineStagesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pipeline_id):
        org = _get_org(request)
        stages = PipelineService.get_stages(pipeline_id, org)
        return Response(PipelineStageSerializer(stages, many=True).data)


# ─── Activities ───────────────────────────────────────────────────────────────

class ActivityListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filters = {k: v for k, v in request.query_params.items() if k in ('type', 'lead', 'contact', 'deal')}
        activities = ActivityService.list(org, request.user, filters)
        return Response(ActivitySerializer(activities, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = ActivitySerializer(data=request.data)
        if s.is_valid():
            activity = ActivityService.create(s.validated_data, request.user, org)
            return Response(ActivitySerializer(activity).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class ActivityDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, activity_id):
        org = _get_org(request)
        from .models import Activity
        activity = get_object_or_404(Activity, id=activity_id, organization=org)
        s = ActivitySerializer(activity, data=request.data, partial=True)
        if s.is_valid():
            activity = ActivityService.update(activity, s.validated_data, request.user, org)
            return Response(ActivitySerializer(activity).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, activity_id):
        org = _get_org(request)
        from .models import Activity
        activity = get_object_or_404(Activity, id=activity_id, organization=org)
        ActivityService.delete(activity, request.user, org)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Products ─────────────────────────────────────────────────────────────────

class ProductListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        products = ProductService.list(org)
        return Response(ProductSerializer(products, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = ProductSerializer(data=request.data)
        if s.is_valid():
            product = ProductService.create(s.validated_data, request.user, org)
            return Response(ProductSerializer(product).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class ProductDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, product_id):
        org = _get_org(request)
        product = ProductService.get(product_id, org)
        s = ProductSerializer(product, data=request.data, partial=True)
        if s.is_valid():
            product = ProductService.update(product, s.validated_data, request.user)
            return Response(ProductSerializer(product).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── Quotes ───────────────────────────────────────────────────────────────────

class QuoteListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        quotes = QuoteService.list(org, request.user)
        return Response(QuoteSerializer(quotes, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = QuoteSerializer(data=request.data)
        if s.is_valid():
            quote = QuoteService.create(s.validated_data, request.user, org)
            return Response(QuoteSerializer(quote).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class QuoteDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, quote_id):
        org = _get_org(request)
        quote = QuoteService.get(quote_id, org)
        return Response(QuoteSerializer(quote).data)

    def patch(self, request, quote_id):
        org = _get_org(request)
        quote = QuoteService.get(quote_id, org)
        s = QuoteSerializer(quote, data=request.data, partial=True)
        if s.is_valid():
            quote = QuoteService.update(quote, s.validated_data, request.user)
            return Response(QuoteSerializer(quote).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class QuoteLineItemView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, quote_id):
        org = _get_org(request)
        quote = QuoteService.get(quote_id, org)
        s = QuoteLineItemSerializer(data=request.data)
        if s.is_valid():
            item = QuoteService.add_line_item(quote, s.validated_data, request.user)
            return Response(QuoteLineItemSerializer(item).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, quote_id, line_item_id):
        org = _get_org(request)
        quote = QuoteService.get(quote_id, org)
        QuoteService.remove_line_item(line_item_id, quote, request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)
