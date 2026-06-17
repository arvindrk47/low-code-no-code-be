from rest_framework import serializers
from .models import Account, Contact, Pipeline, PipelineStage, Lead, Deal, Activity, Product, Quote, QuoteLineItem
from apps.users.serializers import UserSerializer


class AccountSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source='owner.get_full_name', read_only=True)

    class Meta:
        model = Account
        fields = [
            'id', 'name', 'industry', 'account_type', 'size', 'website', 'email',
            'phone', 'annual_revenue', 'address', 'tags', 'notes', 'owner',
            'owner_name', 'parent_account', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ContactSerializer(serializers.ModelSerializer):
    full_name  = serializers.CharField(source='get_full_name', read_only=True)
    owner_name = serializers.CharField(source='owner.get_full_name', read_only=True)
    account_name = serializers.CharField(source='account.name', read_only=True)

    class Meta:
        model = Contact
        fields = [
            'id', 'first_name', 'last_name', 'full_name', 'email', 'phone', 'mobile',
            'title', 'department', 'source', 'address', 'social', 'do_not_contact',
            'tags', 'notes', 'owner', 'owner_name', 'account', 'account_name',
            'is_deleted', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PipelineStageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PipelineStage
        fields = ['id', 'name', 'order', 'probability', 'color', 'is_won', 'is_lost']
        read_only_fields = ['id']


class PipelineSerializer(serializers.ModelSerializer):
    stages = PipelineStageSerializer(many=True, read_only=True)

    class Meta:
        model = Pipeline
        fields = ['id', 'name', 'is_default', 'stages', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class LeadSerializer(serializers.ModelSerializer):
    full_name  = serializers.CharField(source='get_full_name', read_only=True)
    owner_name = serializers.CharField(source='owner.get_full_name', read_only=True)

    class Meta:
        model = Lead
        fields = [
            'id', 'first_name', 'last_name', 'full_name', 'email', 'phone',
            'company', 'title', 'source', 'status', 'score', 'notes', 'tags',
            'owner', 'owner_name', 'converted_at', 'converted_to_contact',
            'converted_to_deal', 'is_deleted', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'converted_at', 'converted_to_contact', 'converted_to_deal', 'created_at', 'updated_at']


class DealSerializer(serializers.ModelSerializer):
    owner_name   = serializers.CharField(source='owner.get_full_name', read_only=True)
    account_name = serializers.CharField(source='account.name', read_only=True)
    contact_name = serializers.CharField(source='contact.get_full_name', read_only=True)
    stage_name   = serializers.CharField(source='stage.name', read_only=True)
    stage_color  = serializers.CharField(source='stage.color', read_only=True)

    class Meta:
        model = Deal
        fields = [
            'id', 'name', 'amount', 'currency', 'probability', 'expected_close_date',
            'actual_close_date', 'source', 'description', 'lost_reason', 'tags',
            'owner', 'owner_name', 'account', 'account_name', 'contact', 'contact_name',
            'pipeline', 'stage', 'stage_name', 'stage_color', 'is_deleted', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ActivitySerializer(serializers.ModelSerializer):
    owner_name   = serializers.CharField(source='owner.get_full_name', read_only=True)
    contact_name = serializers.CharField(source='contact.get_full_name', read_only=True)
    deal_name    = serializers.CharField(source='deal.name', read_only=True)

    class Meta:
        model = Activity
        fields = [
            'id', 'type', 'subject', 'notes', 'status', 'due_date', 'duration_minutes',
            'outcome', 'direction', 'owner', 'owner_name', 'lead', 'contact',
            'contact_name', 'account', 'deal', 'deal_name', 'is_deleted', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'code', 'description', 'category', 'unit_price',
            'currency', 'billing_type', 'is_active', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class QuoteLineItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuoteLineItem
        fields = ['id', 'product', 'name', 'description', 'quantity', 'unit_price', 'discount', 'total', 'sort_order']
        read_only_fields = ['id', 'total']


class QuoteSerializer(serializers.ModelSerializer):
    line_items   = QuoteLineItemSerializer(many=True, read_only=True)
    contact_name = serializers.CharField(source='contact.get_full_name', read_only=True)
    deal_name    = serializers.CharField(source='deal.name', read_only=True)

    class Meta:
        model = Quote
        fields = [
            'id', 'title', 'quote_number', 'status', 'valid_until', 'discount_type',
            'discount_value', 'tax_rate', 'subtotal', 'total', 'notes', 'terms',
            'deal', 'deal_name', 'contact', 'contact_name', 'line_items', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'quote_number', 'subtotal', 'total', 'created_at', 'updated_at']
