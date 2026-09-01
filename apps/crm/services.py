from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import ValidationError, PermissionDenied
from .models import Account, Contact, Pipeline, PipelineStage, Lead, Deal, Activity, Product, Quote, QuoteLineItem
from apps.users.models import UserRole, Permission


# ─── Permission helper ────────────────────────────────────────────────────────

def _user_has_perm(user, org, codename):
    return UserRole.objects.filter(
        user=user, organization=org, is_active=True,
        role__role_permissions__permission__codename=codename,
    ).exists()


def _require_perm(user, org, codename):
    if not _user_has_perm(user, org, codename):
        raise PermissionDenied(f'Permission required: {codename}')


def _is_manager(user, org):
    return _user_has_perm(user, org, 'crm.view_all_leads')


# ─── Account Service ──────────────────────────────────────────────────────────

class AccountService:
    @staticmethod
    def list(org, user):
        qs = Account.objects.filter(organization=org, is_deleted=False).select_related('owner')
        if not _is_manager(user, org):
            qs = qs.filter(owner=user)
        return qs.order_by('-created_at')

    @staticmethod
    def get(account_id, org):
        return get_object_or_404(Account, id=account_id, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        return Account.objects.create(**data, organization=org, created_by=user, updated_by=user)

    @staticmethod
    def update(account, data, user, org):
        if not _is_manager(user, org) and account.owner != user:
            raise PermissionDenied('You can only edit your own accounts.')
        for field, value in data.items():
            setattr(account, field, value)
        account.updated_by = user
        account.save()
        return account

    @staticmethod
    def delete(account, user, org):
        _require_perm(user, org, 'crm.delete_lead')
        account.is_deleted = True
        account.save()


# ─── Contact Service ──────────────────────────────────────────────────────────

class ContactService:
    @staticmethod
    def list(org, user):
        qs = Contact.objects.filter(organization=org, is_deleted=False).select_related('owner', 'account')
        if not _is_manager(user, org):
            qs = qs.filter(owner=user)
        return qs.order_by('-created_at')

    @staticmethod
    def get(contact_id, org):
        return get_object_or_404(Contact, id=contact_id, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        return Contact.objects.create(**data, organization=org, created_by=user, updated_by=user)

    @staticmethod
    def update(contact, data, user, org):
        if not _is_manager(user, org) and contact.owner != user:
            raise PermissionDenied('You can only edit your own contacts.')
        for field, value in data.items():
            setattr(contact, field, value)
        contact.updated_by = user
        contact.save()
        return contact

    @staticmethod
    def delete(contact, user, org):
        _require_perm(user, org, 'crm.delete_lead')
        contact.is_deleted = True
        contact.save()


# ─── Lead Service ─────────────────────────────────────────────────────────────

class LeadService:
    @staticmethod
    def list(org, user):
        qs = Lead.objects.filter(organization=org, is_deleted=False).select_related('owner')
        if not _is_manager(user, org):
            qs = qs.filter(owner=user)
        return qs.order_by('-created_at')

    @staticmethod
    def get(lead_id, org):
        return get_object_or_404(Lead, id=lead_id, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        return Lead.objects.create(**data, organization=org, created_by=user, updated_by=user)

    @staticmethod
    def update(lead, data, user, org):
        if not _is_manager(user, org) and lead.owner != user:
            raise PermissionDenied('You can only edit your own leads.')
        for field, value in data.items():
            setattr(lead, field, value)
        lead.updated_by = user
        lead.save()
        return lead

    @staticmethod
    def delete(lead, user, org):
        _require_perm(user, org, 'crm.delete_lead')
        lead.is_deleted = True
        lead.save()

    @staticmethod
    def convert(lead, user, org, deal_data=None):
        if lead.status == 'converted':
            raise ValidationError('Lead is already converted.')
        contact = Contact.objects.create(
            organization=org,
            first_name=lead.first_name,
            last_name=lead.last_name,
            email=lead.email,
            phone=lead.phone,
            title=lead.title,
            source=lead.source,
            owner=lead.owner,
            created_by=user,
            updated_by=user,
        )
        deal = None
        if deal_data:
            pipeline = Pipeline.objects.filter(organization=org, is_default=True).first()
            stage = PipelineStage.objects.filter(pipeline=pipeline).order_by('order').first() if pipeline else None
            deal = Deal.objects.create(
                organization=org,
                name=deal_data.get('name', f'Deal — {lead.get_full_name()}'),
                contact=contact,
                owner=lead.owner,
                pipeline=pipeline,
                stage=stage,
                amount=deal_data.get('amount'),
                created_by=user,
                updated_by=user,
            )
        lead.status = 'converted'
        lead.converted_at = timezone.now()
        lead.converted_to_contact = contact
        lead.converted_to_deal = deal
        lead.save()
        return {'lead': lead, 'contact': contact, 'deal': deal}


# ─── Deal Service ─────────────────────────────────────────────────────────────

class DealService:
    @staticmethod
    def list(org, user):
        qs = Deal.objects.filter(organization=org, is_deleted=False).select_related('owner', 'account', 'stage')
        if not _is_manager(user, org):
            qs = qs.filter(owner=user)
        return qs.order_by('-created_at')

    @staticmethod
    def get(deal_id, org):
        return get_object_or_404(Deal, id=deal_id, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        return Deal.objects.create(**data, organization=org, created_by=user, updated_by=user)

    @staticmethod
    def update(deal, data, user, org):
        if not _is_manager(user, org) and deal.owner != user:
            raise PermissionDenied('You can only edit your own deals.')
        for field, value in data.items():
            setattr(deal, field, value)
        deal.updated_by = user
        deal.save()
        return deal

    @staticmethod
    def move_stage(deal, stage_id, user, org):
        stage = get_object_or_404(PipelineStage, id=stage_id)
        if not _is_manager(user, org) and deal.owner != user:
            raise PermissionDenied('You can only move your own deals.')
        deal.stage = stage
        deal.probability = stage.probability
        if stage.is_won:
            deal.actual_close_date = timezone.now().date()
        deal.updated_by = user
        deal.save()
        return deal

    @staticmethod
    def delete(deal, user, org):
        _require_perm(user, org, 'crm.delete_lead')
        deal.is_deleted = True
        deal.save()


# ─── Pipeline Service ─────────────────────────────────────────────────────────

class PipelineService:
    @staticmethod
    def list(org):
        return Pipeline.objects.filter(organization=org).prefetch_related('stages')

    @staticmethod
    def get(pipeline_id, org):
        return get_object_or_404(Pipeline, id=pipeline_id, organization=org)

    @staticmethod
    def create(data, org):
        stages_data = data.pop('stages', [])
        pipeline = Pipeline.objects.create(**data, organization=org)
        for i, s in enumerate(stages_data):
            PipelineStage.objects.create(pipeline=pipeline, order=i, **s)
        return pipeline

    @staticmethod
    def get_stages(pipeline_id, org):
        pipeline = PipelineService.get(pipeline_id, org)
        return pipeline.stages.all()


# ─── Activity Service ─────────────────────────────────────────────────────────

class ActivityService:
    @staticmethod
    def list(org, user, filters=None):
        qs = Activity.objects.filter(organization=org, is_deleted=False).select_related('owner', 'contact', 'deal')
        if not _is_manager(user, org):
            qs = qs.filter(owner=user)
        if filters:
            if filters.get('type'):
                qs = qs.filter(type=filters['type'])
            if filters.get('lead'):
                qs = qs.filter(lead_id=filters['lead'])
            if filters.get('contact'):
                qs = qs.filter(contact_id=filters['contact'])
            if filters.get('deal'):
                qs = qs.filter(deal_id=filters['deal'])
        return qs.order_by('-created_at')

    @staticmethod
    def create(data, user, org):
        return Activity.objects.create(**data, organization=org, created_by=user, updated_by=user)

    @staticmethod
    def update(activity, data, user, org):
        if not _is_manager(user, org) and activity.owner != user:
            raise PermissionDenied('You can only edit your own activities.')
        for field, value in data.items():
            setattr(activity, field, value)
        activity.updated_by = user
        activity.save()
        return activity

    @staticmethod
    def delete(activity, user, org):
        if not _is_manager(user, org) and activity.owner != user:
            raise PermissionDenied('You can only delete your own activities.')
        activity.is_deleted = True
        activity.save()


# ─── Product Service ──────────────────────────────────────────────────────────

class ProductService:
    @staticmethod
    def list(org):
        return Product.objects.filter(organization=org).order_by('name')

    @staticmethod
    def get(product_id, org):
        return get_object_or_404(Product, id=product_id, organization=org)

    @staticmethod
    def create(data, user, org):
        return Product.objects.create(**data, organization=org, created_by=user, updated_by=user)

    @staticmethod
    def update(product, data, user):
        for field, value in data.items():
            setattr(product, field, value)
        product.updated_by = user
        product.save()
        return product


# ─── Quote Service ────────────────────────────────────────────────────────────

class QuoteService:
    @staticmethod
    def next_quote_number(org):
        year = timezone.now().year
        count = Quote.objects.filter(organization=org, quote_number__startswith=f'Q-{year}-').count()
        return f'Q-{year}-{str(count + 1).zfill(3)}'

    @staticmethod
    def list(org, user):
        qs = Quote.objects.filter(organization=org).select_related('deal', 'contact')
        if not _is_manager(user, org):
            qs = qs.filter(created_by=user)
        return qs.order_by('-created_at')

    @staticmethod
    def get(quote_id, org):
        return get_object_or_404(Quote, id=quote_id, organization=org)

    @staticmethod
    def create(data, user, org):
        data['quote_number'] = QuoteService.next_quote_number(org)
        return Quote.objects.create(**data, organization=org, created_by=user, updated_by=user)

    @staticmethod
    def update(quote, data, user):
        for field, value in data.items():
            setattr(quote, field, value)
        quote.updated_by = user
        quote.save()
        QuoteService.recalc_totals(quote)
        return quote

    @staticmethod
    def recalc_totals(quote):
        items = quote.line_items.all()
        subtotal = sum(item.total for item in items)
        if quote.discount_type == 'percent':
            discount_amount = subtotal * (quote.discount_value / 100)
        else:
            discount_amount = quote.discount_value
        after_discount = subtotal - discount_amount
        tax_amount = after_discount * (quote.tax_rate / 100)
        quote.subtotal = subtotal
        quote.total = after_discount + tax_amount
        quote.save(update_fields=['subtotal', 'total'])

    @staticmethod
    def add_line_item(quote, data, user):
        item = QuoteLineItem.objects.create(quote=quote, **data)
        item.total = item.quantity * item.unit_price - item.discount
        item.save()
        QuoteService.recalc_totals(quote)
        return item

    @staticmethod
    def remove_line_item(line_item_id, quote, user):
        item = get_object_or_404(QuoteLineItem, id=line_item_id, quote=quote)
        item.delete()
        QuoteService.recalc_totals(quote)


# ─── Dashboard Stats ──────────────────────────────────────────────────────────

class CRMDashboardService:
    @staticmethod
    def get_stats(org, user):
        from django.db.models import Sum, Count
        from datetime import date

        lead_qs = Lead.objects.filter(organization=org, is_deleted=False)
        deal_qs = Deal.objects.filter(organization=org, is_deleted=False)
        contact_qs = Contact.objects.filter(organization=org, is_deleted=False)

        if not _is_manager(user, org):
            lead_qs = lead_qs.filter(owner=user)
            deal_qs = deal_qs.filter(owner=user)
            contact_qs = contact_qs.filter(owner=user)

        today = date.today()
        won_stages = PipelineStage.objects.filter(pipeline__organization=org, is_won=True)

        pipeline_value = deal_qs.exclude(
            stage__in=won_stages
        ).aggregate(total=Sum('amount'))['total'] or 0

        won_this_month = deal_qs.filter(
            stage__in=won_stages,
            actual_close_date__year=today.year,
            actual_close_date__month=today.month,
        ).aggregate(total=Sum('amount'))['total'] or 0

        total_deals = deal_qs.count()
        won_deals = deal_qs.filter(stage__in=won_stages).count()
        win_rate = round((won_deals / total_deals * 100) if total_deals else 0)

        new_contacts_this_month = contact_qs.filter(
            created_at__year=today.year,
            created_at__month=today.month,
        ).count()

        return {
            'pipeline_value': float(pipeline_value),
            'won_this_month': float(won_this_month),
            'win_rate': win_rate,
            'new_contacts': new_contacts_this_month,
            'open_deals': deal_qs.exclude(stage__in=won_stages).count(),
            'total_leads': lead_qs.count(),
        }
