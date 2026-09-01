from rest_framework import serializers
from .models import (
    Category, SLAPolicy, Ticket, TicketComment, TicketAttachment, SLABreach,
    Problem, Change, ChangeApproval, Release,
    ServiceCatalogItem, ServiceRequest, Asset, AssignmentRule,
)


# ─── Category ─────────────────────────────────────────────────────────────────

class CategorySerializer(serializers.ModelSerializer):
    parent_name = serializers.CharField(source='parent.name', read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'icon', 'color', 'order', 'is_active', 'parent', 'parent_name', 'created_at']
        read_only_fields = ['id', 'created_at']


# ─── SLA Policy ───────────────────────────────────────────────────────────────

class SLAPolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = SLAPolicy
        fields = ['id', 'name', 'priority', 'response_time_hours', 'resolution_time_hours', 'is_default', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


# ─── Ticket ───────────────────────────────────────────────────────────────────

class TicketListSerializer(serializers.ModelSerializer):
    submitter_name = serializers.CharField(source='submitter.get_full_name', read_only=True)
    assignee_name  = serializers.CharField(source='assignee.get_full_name', read_only=True)
    category_name  = serializers.CharField(source='category.name', read_only=True)
    team_name      = serializers.CharField(source='team.name', read_only=True)

    class Meta:
        model = Ticket
        fields = [
            'id', 'ticket_number', 'title', 'type', 'status', 'priority', 'channel',
            'category', 'category_name', 'submitter', 'submitter_name',
            'assignee', 'assignee_name', 'team', 'team_name',
            'tags', 'due_at', 'estimated_duration_hours',
            'first_response_at', 'resolved_at', 'closed_at',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'ticket_number', 'created_at', 'updated_at']


class TicketDetailSerializer(serializers.ModelSerializer):
    submitter_name = serializers.CharField(source='submitter.get_full_name', read_only=True)
    assignee_name  = serializers.CharField(source='assignee.get_full_name', read_only=True)
    category_name  = serializers.CharField(source='category.name', read_only=True)
    team_name      = serializers.CharField(source='team.name', read_only=True)
    sla_policy_name= serializers.CharField(source='sla_policy.name', read_only=True)

    class Meta:
        model = Ticket
        fields = [
            'id', 'ticket_number', 'title', 'description', 'type', 'status', 'priority', 'channel',
            'category', 'category_name', 'submitter', 'submitter_name',
            'assignee', 'assignee_name', 'team', 'team_name',
            'sla_policy', 'sla_policy_name', 'tags', 'custom_fields',
            'due_at', 'estimated_duration_hours',
            'first_response_at', 'resolved_at', 'closed_at',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'ticket_number', 'created_at', 'updated_at']


# ─── Ticket Comment ───────────────────────────────────────────────────────────

class TicketCommentSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)

    class Meta:
        model = TicketComment
        fields = ['id', 'content', 'is_internal', 'author', 'author_name', 'created_at', 'updated_at']
        read_only_fields = ['id', 'author', 'created_at', 'updated_at']


# ─── Ticket Attachment ────────────────────────────────────────────────────────

class TicketAttachmentSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(source='uploaded_by.get_full_name', read_only=True)

    class Meta:
        model = TicketAttachment
        fields = ['id', 'file_name', 'file_url', 'file_size', 'mime_type', 'uploaded_by', 'uploaded_by_name', 'created_at']
        read_only_fields = ['id', 'uploaded_by', 'created_at']


# ─── SLA Breach ───────────────────────────────────────────────────────────────

class SLABreachSerializer(serializers.ModelSerializer):
    class Meta:
        model = SLABreach
        fields = ['id', 'breach_type', 'breached_at', 'created_at']
        read_only_fields = ['id', 'created_at']


# ─── Problem ──────────────────────────────────────────────────────────────────

class ProblemListSerializer(serializers.ModelSerializer):
    assignee_name = serializers.CharField(source='assignee.get_full_name', read_only=True)
    ticket_count  = serializers.IntegerField(source='linked_tickets.count', read_only=True)

    class Meta:
        model = Problem
        fields = [
            'id', 'problem_number', 'title', 'status', 'priority',
            'assignee', 'assignee_name', 'ticket_count', 'tags',
            'resolved_at', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'problem_number', 'created_at', 'updated_at']


class ProblemDetailSerializer(serializers.ModelSerializer):
    assignee_name  = serializers.CharField(source='assignee.get_full_name', read_only=True)
    linked_tickets = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = Problem
        fields = [
            'id', 'problem_number', 'title', 'description', 'status', 'priority',
            'root_cause', 'workaround', 'resolution',
            'assignee', 'assignee_name', 'team', 'linked_tickets', 'tags',
            'resolved_at', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'problem_number', 'created_at', 'updated_at']


# ─── Change ───────────────────────────────────────────────────────────────────

class ChangeListSerializer(serializers.ModelSerializer):
    assignee_name = serializers.CharField(source='assignee.get_full_name', read_only=True)

    class Meta:
        model = Change
        fields = [
            'id', 'change_number', 'title', 'type', 'status', 'risk', 'impact',
            'assignee', 'assignee_name', 'planned_start', 'planned_end', 'tags',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'change_number', 'created_at', 'updated_at']


class ChangeDetailSerializer(serializers.ModelSerializer):
    assignee_name  = serializers.CharField(source='assignee.get_full_name', read_only=True)
    linked_tickets = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = Change
        fields = [
            'id', 'change_number', 'title', 'description', 'type', 'status', 'risk', 'impact',
            'justification', 'implementation_plan', 'rollback_plan', 'test_plan',
            'planned_start', 'planned_end', 'actual_start', 'actual_end',
            'assignee', 'assignee_name', 'team', 'linked_tickets', 'tags',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'change_number', 'created_at', 'updated_at']


# ─── Change Approval ──────────────────────────────────────────────────────────

class ChangeApprovalSerializer(serializers.ModelSerializer):
    approver_name = serializers.CharField(source='approver.get_full_name', read_only=True)

    class Meta:
        model = ChangeApproval
        fields = ['id', 'approver', 'approver_name', 'status', 'comment', 'order', 'decided_at', 'created_at']
        read_only_fields = ['id', 'decided_at', 'created_at']


# ─── Release ──────────────────────────────────────────────────────────────────

class ReleaseListSerializer(serializers.ModelSerializer):
    assignee_name = serializers.CharField(source='assignee.get_full_name', read_only=True)

    class Meta:
        model = Release
        fields = [
            'id', 'release_number', 'title', 'version', 'status',
            'assignee', 'assignee_name', 'planned_date', 'actual_date', 'tags',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'release_number', 'created_at', 'updated_at']


class ReleaseDetailSerializer(serializers.ModelSerializer):
    assignee_name  = serializers.CharField(source='assignee.get_full_name', read_only=True)
    linked_changes = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = Release
        fields = [
            'id', 'release_number', 'title', 'description', 'version', 'status',
            'assignee', 'assignee_name', 'planned_date', 'actual_date',
            'linked_changes', 'tags', 'notes',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'release_number', 'created_at', 'updated_at']


# ─── Service Catalog Item ─────────────────────────────────────────────────────

class ServiceCatalogItemSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = ServiceCatalogItem
        fields = [
            'id', 'name', 'description', 'icon', 'category', 'category_name',
            'price', 'currency', 'approval_required', 'fulfillment_time_hours',
            'sla_policy', 'form_schema', 'is_active', 'order', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']


# ─── Service Request ──────────────────────────────────────────────────────────

class ServiceRequestSerializer(serializers.ModelSerializer):
    ticket_number      = serializers.CharField(source='ticket.ticket_number', read_only=True)
    catalog_item_name  = serializers.CharField(source='catalog_item.name', read_only=True)
    requested_for_name = serializers.CharField(source='requested_for.get_full_name', read_only=True)

    class Meta:
        model = ServiceRequest
        fields = ['id', 'ticket', 'ticket_number', 'catalog_item', 'catalog_item_name',
                  'requested_for', 'requested_for_name', 'form_data', 'created_at']
        read_only_fields = ['id', 'created_at']


# ─── Asset ────────────────────────────────────────────────────────────────────

class AssetListSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source='assigned_to.get_full_name', read_only=True)

    class Meta:
        model = Asset
        fields = [
            'id', 'name', 'asset_tag', 'type', 'status',
            'manufacturer', 'model', 'assigned_to', 'assigned_to_name',
            'location', 'department', 'warranty_expiry', 'tags', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class AssetDetailSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source='assigned_to.get_full_name', read_only=True)

    class Meta:
        model = Asset
        fields = [
            'id', 'name', 'asset_tag', 'type', 'status',
            'manufacturer', 'model', 'serial_number',
            'assigned_to', 'assigned_to_name', 'location', 'department',
            'purchased_date', 'warranty_expiry', 'purchase_price', 'depreciation_rate',
            'notes', 'tags', 'custom_fields', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


# ─── Assignment Rule ──────────────────────────────────────────────────────────

class AssignmentRuleSerializer(serializers.ModelSerializer):
    assignee_name = serializers.CharField(source='assignee.get_full_name', read_only=True)
    team_name     = serializers.CharField(source='team.name', read_only=True)

    class Meta:
        model = AssignmentRule
        fields = ['id', 'name', 'conditions', 'assignee', 'assignee_name',
                  'team', 'team_name', 'priority', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']
