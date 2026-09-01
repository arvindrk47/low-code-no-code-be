from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from .models import (
    Category, SLAPolicy, Ticket, TicketComment, TicketAttachment, SLABreach,
    Problem, Change, ChangeApproval, Release,
    ServiceCatalogItem, ServiceRequest, Asset, AssignmentRule,
)


# ─── Category ─────────────────────────────────────────────────────────────────

class CategoryService:
    @staticmethod
    def list(org):
        return Category.objects.filter(organization=org, is_active=True).select_related('parent')

    @staticmethod
    def get(category_id, org):
        return get_object_or_404(Category, id=category_id, organization=org)

    @staticmethod
    def create(data, user, org):
        return Category.objects.create(**data, organization=org, created_by=user)

    @staticmethod
    def update(category, data, user):
        for field, value in data.items():
            setattr(category, field, value)
        category.save()
        return category

    @staticmethod
    def delete(category):
        category.is_active = False
        category.save()


# ─── SLA Policy ───────────────────────────────────────────────────────────────

class SLAPolicyService:
    @staticmethod
    def list(org):
        return SLAPolicy.objects.filter(organization=org, is_active=True)

    @staticmethod
    def get(policy_id, org):
        return get_object_or_404(SLAPolicy, id=policy_id, organization=org)

    @staticmethod
    def create(data, user, org):
        if data.get('is_default'):
            SLAPolicy.objects.filter(organization=org, priority=data.get('priority'), is_default=True).update(is_default=False)
        return SLAPolicy.objects.create(**data, organization=org, created_by=user)

    @staticmethod
    def update(policy, data, user):
        if data.get('is_default'):
            SLAPolicy.objects.filter(organization=policy.organization, priority=policy.priority, is_default=True).exclude(id=policy.id).update(is_default=False)
        for field, value in data.items():
            setattr(policy, field, value)
        policy.save()
        return policy


# ─── Ticket ───────────────────────────────────────────────────────────────────

class TicketService:
    @staticmethod
    def list(org, filters=None):
        qs = Ticket.objects.filter(organization=org, is_deleted=False).select_related(
            'category', 'submitter', 'assignee', 'team', 'sla_policy'
        )
        if filters:
            if filters.get('status'):
                qs = qs.filter(status=filters['status'])
            if filters.get('priority'):
                qs = qs.filter(priority=filters['priority'])
            if filters.get('type'):
                qs = qs.filter(type=filters['type'])
            if filters.get('assignee'):
                qs = qs.filter(assignee_id=filters['assignee'])
            if filters.get('team'):
                qs = qs.filter(team_id=filters['team'])
            if filters.get('search'):
                qs = qs.filter(title__icontains=filters['search'])
            if filters.get('unassigned') == 'true':
                qs = qs.filter(assignee__isnull=True)
        return qs.order_by('-created_at')

    @staticmethod
    def get(ticket_id, org):
        return get_object_or_404(Ticket, id=ticket_id, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        ticket = Ticket.objects.create(
            **data,
            organization=org,
            submitter=user,
            created_by=user,
            updated_by=user,
        )
        return ticket

    @staticmethod
    def update(ticket, data, user):
        from datetime import timedelta
        old_status = ticket.status
        duration_changed = 'estimated_duration_hours' in data
        for field, value in data.items():
            setattr(ticket, field, value)
        ticket.updated_by = user
        now = timezone.now()
        if duration_changed and ticket.estimated_duration_hours:
            ticket.due_at = ticket.created_at + timedelta(hours=float(ticket.estimated_duration_hours))
        if ticket.status in ('resolved',) and old_status not in ('resolved', 'closed') and not ticket.resolved_at:
            ticket.resolved_at = now
        if ticket.status == 'closed' and not ticket.closed_at:
            ticket.closed_at = now
        ticket.save()
        return ticket

    @staticmethod
    def delete(ticket, user):
        ticket.is_deleted = True
        ticket.updated_by = user
        ticket.save()

    @staticmethod
    def list_for_user(user, org):
        return Ticket.objects.filter(organization=org, submitter=user, is_deleted=False).order_by('-created_at')

    @staticmethod
    def list_assigned_to(user, org):
        return Ticket.objects.filter(organization=org, assignee=user, is_deleted=False).order_by('-created_at')


# ─── Ticket Comment ───────────────────────────────────────────────────────────

class TicketCommentService:
    @staticmethod
    def list(ticket):
        return TicketComment.objects.filter(ticket=ticket, is_deleted=False).select_related('author')

    @staticmethod
    def create(ticket, data, user):
        comment = TicketComment.objects.create(ticket=ticket, author=user, **data)
        if not ticket.first_response_at and user != ticket.submitter:
            Ticket.objects.filter(id=ticket.id).update(first_response_at=timezone.now())
        return comment

    @staticmethod
    def update(comment_id, ticket, data, user):
        comment = get_object_or_404(TicketComment, id=comment_id, ticket=ticket, is_deleted=False)
        for field, value in data.items():
            setattr(comment, field, value)
        comment.save()
        return comment

    @staticmethod
    def delete(comment_id, ticket):
        comment = get_object_or_404(TicketComment, id=comment_id, ticket=ticket)
        comment.is_deleted = True
        comment.save()


# ─── Ticket Attachment ────────────────────────────────────────────────────────

class TicketAttachmentService:
    @staticmethod
    def list(ticket):
        return TicketAttachment.objects.filter(ticket=ticket)

    @staticmethod
    def create(ticket, data, user):
        return TicketAttachment.objects.create(ticket=ticket, uploaded_by=user, **data)


# ─── Problem ──────────────────────────────────────────────────────────────────

class ProblemService:
    @staticmethod
    def list(org, filters=None):
        qs = Problem.objects.filter(organization=org, is_deleted=False).select_related('assignee', 'team')
        if filters:
            if filters.get('status'):
                qs = qs.filter(status=filters['status'])
            if filters.get('priority'):
                qs = qs.filter(priority=filters['priority'])
            if filters.get('search'):
                qs = qs.filter(title__icontains=filters['search'])
        return qs.order_by('-created_at')

    @staticmethod
    def get(problem_id, org):
        return get_object_or_404(Problem, id=problem_id, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        linked_tickets = data.pop('linked_tickets', [])
        problem = Problem.objects.create(**data, organization=org, created_by=user, updated_by=user)
        if linked_tickets:
            problem.linked_tickets.set(linked_tickets)
        return problem

    @staticmethod
    def update(problem, data, user):
        linked_tickets = data.pop('linked_tickets', None)
        old_status = problem.status
        for field, value in data.items():
            setattr(problem, field, value)
        problem.updated_by = user
        if problem.status == 'resolved' and old_status != 'resolved' and not problem.resolved_at:
            problem.resolved_at = timezone.now()
        problem.save()
        if linked_tickets is not None:
            problem.linked_tickets.set(linked_tickets)
        return problem

    @staticmethod
    def delete(problem, user):
        problem.is_deleted = True
        problem.updated_by = user
        problem.save()


# ─── Change ───────────────────────────────────────────────────────────────────

class ChangeService:
    @staticmethod
    def list(org, filters=None):
        qs = Change.objects.filter(organization=org, is_deleted=False).select_related('assignee', 'team')
        if filters:
            if filters.get('status'):
                qs = qs.filter(status=filters['status'])
            if filters.get('type'):
                qs = qs.filter(type=filters['type'])
            if filters.get('search'):
                qs = qs.filter(title__icontains=filters['search'])
        return qs.order_by('-created_at')

    @staticmethod
    def get(change_id, org):
        return get_object_or_404(Change, id=change_id, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        linked_tickets = data.pop('linked_tickets', [])
        change = Change.objects.create(**data, organization=org, created_by=user, updated_by=user)
        if linked_tickets:
            change.linked_tickets.set(linked_tickets)
        return change

    @staticmethod
    def update(change, data, user):
        linked_tickets = data.pop('linked_tickets', None)
        for field, value in data.items():
            setattr(change, field, value)
        change.updated_by = user
        change.save()
        if linked_tickets is not None:
            change.linked_tickets.set(linked_tickets)
        return change

    @staticmethod
    def delete(change, user):
        change.is_deleted = True
        change.updated_by = user
        change.save()


# ─── Change Approval ──────────────────────────────────────────────────────────

class ChangeApprovalService:
    @staticmethod
    def list(change):
        return ChangeApproval.objects.filter(change=change).select_related('approver')

    @staticmethod
    def add(change, data):
        return ChangeApproval.objects.create(change=change, **data)

    @staticmethod
    def decide(approval_id, change, status, comment, user):
        approval = get_object_or_404(ChangeApproval, id=approval_id, change=change, approver=user)
        if approval.status != 'pending':
            raise ValidationError('This approval has already been decided.')
        approval.status = status
        approval.comment = comment
        approval.decided_at = timezone.now()
        approval.save()
        return approval


# ─── Release ──────────────────────────────────────────────────────────────────

class ReleaseService:
    @staticmethod
    def list(org, filters=None):
        qs = Release.objects.filter(organization=org, is_deleted=False).select_related('assignee')
        if filters:
            if filters.get('status'):
                qs = qs.filter(status=filters['status'])
            if filters.get('search'):
                qs = qs.filter(title__icontains=filters['search'])
        return qs.order_by('-created_at')

    @staticmethod
    def get(release_id, org):
        return get_object_or_404(Release, id=release_id, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        linked_changes = data.pop('linked_changes', [])
        release = Release.objects.create(**data, organization=org, created_by=user, updated_by=user)
        if linked_changes:
            release.linked_changes.set(linked_changes)
        return release

    @staticmethod
    def update(release, data, user):
        linked_changes = data.pop('linked_changes', None)
        for field, value in data.items():
            setattr(release, field, value)
        release.updated_by = user
        release.save()
        if linked_changes is not None:
            release.linked_changes.set(linked_changes)
        return release

    @staticmethod
    def delete(release, user):
        release.is_deleted = True
        release.updated_by = user
        release.save()


# ─── Service Catalog ──────────────────────────────────────────────────────────

class ServiceCatalogService:
    @staticmethod
    def list(org, filters=None):
        qs = ServiceCatalogItem.objects.filter(organization=org, is_active=True).select_related('category', 'sla_policy')
        if filters:
            if filters.get('category'):
                qs = qs.filter(category_id=filters['category'])
            if filters.get('search'):
                qs = qs.filter(name__icontains=filters['search'])
        return qs.order_by('order', 'name')

    @staticmethod
    def get(item_id, org):
        return get_object_or_404(ServiceCatalogItem, id=item_id, organization=org)

    @staticmethod
    def create(data, user, org):
        return ServiceCatalogItem.objects.create(**data, organization=org, created_by=user)

    @staticmethod
    def update(item, data, user):
        for field, value in data.items():
            setattr(item, field, value)
        item.save()
        return item


# ─── Service Request ──────────────────────────────────────────────────────────

class ServiceRequestService:
    @staticmethod
    def list(org, filters=None):
        qs = ServiceRequest.objects.filter(ticket__organization=org, ticket__is_deleted=False).select_related(
            'ticket', 'catalog_item', 'requested_for'
        )
        if filters and filters.get('requested_for'):
            qs = qs.filter(requested_for_id=filters['requested_for'])
        return qs.order_by('-created_at')

    @staticmethod
    def get(request_id, org):
        return get_object_or_404(ServiceRequest, id=request_id, ticket__organization=org)

    @staticmethod
    def create(ticket_data, sr_data, user, org):
        from datetime import timedelta
        catalog_item = sr_data.get('catalog_item')
        if catalog_item and catalog_item.fulfillment_time_hours and 'estimated_duration_hours' not in ticket_data:
            ticket_data = {**ticket_data, 'estimated_duration_hours': catalog_item.fulfillment_time_hours}
        ticket = TicketService.create({**ticket_data, 'type': 'service_request'}, user, org)
        if ticket.estimated_duration_hours and not ticket.due_at:
            ticket.due_at = ticket.created_at + timedelta(hours=float(ticket.estimated_duration_hours))
            ticket.save(update_fields=['due_at'])
        sr = ServiceRequest.objects.create(ticket=ticket, **sr_data)
        return sr


# ─── Asset ────────────────────────────────────────────────────────────────────

class AssetService:
    @staticmethod
    def list(org, filters=None):
        qs = Asset.objects.filter(organization=org, is_deleted=False).select_related('assigned_to')
        if filters:
            if filters.get('type'):
                qs = qs.filter(type=filters['type'])
            if filters.get('status'):
                qs = qs.filter(status=filters['status'])
            if filters.get('assigned_to'):
                qs = qs.filter(assigned_to_id=filters['assigned_to'])
            if filters.get('search'):
                from django.db.models import Q
                qs = qs.filter(Q(name__icontains=filters['search']) | Q(asset_tag__icontains=filters['search']))
        return qs.order_by('name')

    @staticmethod
    def get(asset_id, org):
        return get_object_or_404(Asset, id=asset_id, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        return Asset.objects.create(**data, organization=org, created_by=user, updated_by=user)

    @staticmethod
    def update(asset, data, user):
        for field, value in data.items():
            setattr(asset, field, value)
        asset.updated_by = user
        asset.save()
        return asset

    @staticmethod
    def delete(asset, user):
        asset.is_deleted = True
        asset.updated_by = user
        asset.save()


# ─── Assignment Rule ──────────────────────────────────────────────────────────

class AssignmentRuleService:
    @staticmethod
    def list(org):
        return AssignmentRule.objects.filter(organization=org, is_active=True).select_related('assignee', 'team')

    @staticmethod
    def get(rule_id, org):
        return get_object_or_404(AssignmentRule, id=rule_id, organization=org)

    @staticmethod
    def create(data, user, org):
        return AssignmentRule.objects.create(**data, organization=org, created_by=user)

    @staticmethod
    def update(rule, data):
        for field, value in data.items():
            setattr(rule, field, value)
        rule.save()
        return rule

    @staticmethod
    def delete(rule):
        rule.is_active = False
        rule.save()
