from rest_framework import serializers
from .models import HRLeaveType, HRLeaveRequest, HRExpenseClaim, HRExpenseItem, HRCase


class HRLeaveTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = HRLeaveType
        fields = ['id', 'name', 'code', 'days_per_year', 'is_paid', 'requires_approval', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class HRLeaveRequestSerializer(serializers.ModelSerializer):
    leave_type_name = serializers.SerializerMethodField()
    requested_by_name = serializers.SerializerMethodField()
    approver_name = serializers.SerializerMethodField()
    leave_type_id = serializers.UUIDField(write_only=True, required=False)

    class Meta:
        model = HRLeaveRequest
        fields = [
            'id', 'leave_type', 'leave_type_id', 'leave_type_name',
            'requested_by_name', 'approver_name',
            'start_date', 'end_date', 'days', 'reason',
            'status', 'approver_comment', 'reviewed_at',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'status', 'approver_comment', 'reviewed_at', 'created_at', 'updated_at']

    def get_leave_type_name(self, obj):
        return obj.leave_type.name if obj.leave_type else None

    def get_requested_by_name(self, obj):
        u = obj.requested_by
        return f'{u.first_name} {u.last_name}'.strip() or u.email

    def get_approver_name(self, obj):
        if not obj.approver:
            return None
        u = obj.approver
        return f'{u.first_name} {u.last_name}'.strip() or u.email


class HRExpenseItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = HRExpenseItem
        fields = ['id', 'description', 'category', 'amount', 'expense_date', 'receipt_url']
        read_only_fields = ['id']


class HRExpenseClaimSerializer(serializers.ModelSerializer):
    submitted_by_name = serializers.SerializerMethodField()
    approved_by_name = serializers.SerializerMethodField()
    items = HRExpenseItemSerializer(many=True, read_only=True)

    class Meta:
        model = HRExpenseClaim
        fields = [
            'id', 'claim_number', 'title', 'description',
            'total_amount', 'currency', 'status',
            'submission_date', 'approved_date', 'notes',
            'submitted_by_name', 'approved_by_name',
            'items', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'claim_number', 'status', 'submission_date', 'approved_date', 'created_at', 'updated_at']

    def get_submitted_by_name(self, obj):
        u = obj.submitted_by
        return f'{u.first_name} {u.last_name}'.strip() or u.email

    def get_approved_by_name(self, obj):
        if not obj.approved_by:
            return None
        u = obj.approved_by
        return f'{u.first_name} {u.last_name}'.strip() or u.email


class HRCaseSerializer(serializers.ModelSerializer):
    raised_by_name = serializers.SerializerMethodField()
    assigned_to_name = serializers.SerializerMethodField()

    class Meta:
        model = HRCase
        fields = [
            'id', 'case_number', 'case_type', 'subject', 'description',
            'status', 'confidential', 'resolution', 'resolved_at',
            'raised_by_name', 'assigned_to_name',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'case_number', 'status', 'resolution', 'resolved_at', 'created_at', 'updated_at']

    def get_raised_by_name(self, obj):
        u = obj.raised_by
        return f'{u.first_name} {u.last_name}'.strip() or u.email

    def get_assigned_to_name(self, obj):
        if not obj.assigned_to:
            return None
        u = obj.assigned_to
        return f'{u.first_name} {u.last_name}'.strip() or u.email
