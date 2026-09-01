from rest_framework import serializers
from .models import FormDefinition, FormSubmission


class FormDefinitionListSerializer(serializers.ModelSerializer):
    field_count = serializers.SerializerMethodField()

    class Meta:
        model = FormDefinition
        fields = ['id', 'name', 'slug', 'status', 'version', 'created_at', 'updated_at', 'field_count']

    def get_field_count(self, obj):
        return len(obj.fields) if isinstance(obj.fields, list) else 0


class FormDefinitionDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormDefinition
        fields = [
            'id', 'name', 'slug', 'description', 'fields', 'settings',
            'status', 'version', 'is_deleted', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'slug', 'version', 'created_at', 'updated_at']


class FormSubmissionSerializer(serializers.ModelSerializer):
    submitted_by_name = serializers.SerializerMethodField()

    class Meta:
        model = FormSubmission
        fields = [
            'id', 'form', 'reference_number', 'data', 'status',
            'submitted_at', 'submitted_by_name',
        ]

    def get_submitted_by_name(self, obj):
        if obj.submitted_by:
            return f'{obj.submitted_by.first_name} {obj.submitted_by.last_name}'.strip() or obj.submitted_by.email
        return 'Anonymous'


class PublicFormSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormDefinition
        fields = ['id', 'name', 'slug', 'description', 'fields', 'settings']
        read_only_fields = fields
