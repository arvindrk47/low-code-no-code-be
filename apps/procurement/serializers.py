from rest_framework import serializers
from .models import Vendor, PurchaseRequisition, PurchaseOrder, Budget, BudgetLineItem


class VendorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vendor
        fields = [
            'id', 'name', 'code', 'category', 'contact_name', 'contact_email',
            'phone', 'address', 'website', 'status', 'rating',
            'payment_terms', 'tax_id', 'notes', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PurchaseRequisitionSerializer(serializers.ModelSerializer):
    requester_name = serializers.SerializerMethodField()
    approver_name = serializers.SerializerMethodField()

    class Meta:
        model = PurchaseRequisition
        fields = [
            'id', 'pr_number', 'title', 'department', 'priority',
            'items', 'estimated_total', 'currency', 'status',
            'required_by_date', 'justification', 'notes',
            'requester_name', 'approver_name',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'pr_number', 'status', 'created_at', 'updated_at']

    def get_requester_name(self, obj):
        u = obj.requester
        return f'{u.first_name} {u.last_name}'.strip() or u.email

    def get_approver_name(self, obj):
        if not obj.approver:
            return None
        u = obj.approver
        return f'{u.first_name} {u.last_name}'.strip() or u.email


class PurchaseOrderSerializer(serializers.ModelSerializer):
    vendor_name = serializers.SerializerMethodField()
    pr_number = serializers.SerializerMethodField()

    class Meta:
        model = PurchaseOrder
        fields = [
            'id', 'po_number', 'vendor', 'vendor_name', 'requisition', 'pr_number',
            'items', 'total_amount', 'currency', 'status',
            'delivery_date', 'payment_terms', 'notes',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'po_number', 'created_at', 'updated_at']

    def get_vendor_name(self, obj):
        return obj.vendor.name if obj.vendor else None

    def get_pr_number(self, obj):
        return obj.requisition.pr_number if obj.requisition else None


class BudgetLineItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = BudgetLineItem
        fields = ['id', 'category', 'allocated', 'spent', 'month']
        read_only_fields = ['id']


class BudgetSerializer(serializers.ModelSerializer):
    line_items = BudgetLineItemSerializer(many=True, read_only=True)
    utilization_percent = serializers.SerializerMethodField()

    class Meta:
        model = Budget
        fields = [
            'id', 'department', 'fiscal_year',
            'total_budget', 'allocated', 'spent', 'currency',
            'utilization_percent', 'is_active',
            'line_items', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_utilization_percent(self, obj):
        if not obj.total_budget:
            return 0
        return round((float(obj.spent) / float(obj.total_budget)) * 100, 1)
