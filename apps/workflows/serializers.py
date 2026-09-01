from rest_framework import serializers
from .models import WorkflowDefinition, WorkflowInstance, WorkflowStepLog


class WorkflowDefinitionListSerializer(serializers.ModelSerializer):
    created_by_name = serializers.SerializerMethodField()

    class Meta:
        model = WorkflowDefinition
        fields = [
            'id', 'name', 'description', 'status', 'version',
            'trigger_type', 'created_at', 'updated_at', 'created_by_name',
        ]

    def get_created_by_name(self, obj):
        if obj.created_by:
            return obj.created_by.get_full_name() or obj.created_by.email
        return None


class WorkflowDefinitionDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkflowDefinition
        fields = [
            'id', 'name', 'description', 'status', 'version',
            'trigger_type', 'trigger_entity_type', 'trigger_entity_id',
            'trigger_conditions', 'nodes', 'edges',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'version', 'created_at', 'updated_at']


class WorkflowStepLogSerializer(serializers.ModelSerializer):
    actor_name = serializers.SerializerMethodField()

    class Meta:
        model = WorkflowStepLog
        fields = [
            'id', 'node_id', 'node_type', 'node_label', 'status',
            'actor_name', 'decision', 'comment', 'started_at', 'completed_at', 'created_at',
        ]

    def get_actor_name(self, obj):
        if obj.actor:
            return obj.actor.get_full_name() or obj.actor.email
        return None


class WorkflowInstanceSerializer(serializers.ModelSerializer):
    definition_name = serializers.CharField(source='definition.name', read_only=True)
    steps = WorkflowStepLogSerializer(many=True, read_only=True)

    class Meta:
        model = WorkflowInstance
        fields = [
            'id', 'definition', 'definition_name', 'definition_version',
            'status', 'current_node_id', 'entity_type', 'entity_id',
            'started_at', 'completed_at', 'created_at', 'steps',
        ]
