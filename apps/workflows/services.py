from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from .models import WorkflowDefinition, WorkflowInstance, WorkflowStepLog


class WorkflowService:
    @staticmethod
    def list(org, filters=None):
        qs = WorkflowDefinition.objects.filter(organization=org, is_deleted=False)
        if filters:
            if filters.get('status'):
                qs = qs.filter(status=filters['status'])
            if filters.get('search'):
                qs = qs.filter(name__icontains=filters['search'])
        return qs

    @staticmethod
    def get(org, pk):
        return get_object_or_404(WorkflowDefinition, id=pk, organization=org, is_deleted=False)

    @staticmethod
    def create(org, user, data):
        return WorkflowDefinition.objects.create(
            organization=org,
            created_by=user,
            updated_by=user,
            **data,
        )

    @staticmethod
    def update(org, user, pk, data):
        obj = WorkflowService.get(org, pk)
        for field, value in data.items():
            setattr(obj, field, value)
        obj.version += 1
        obj.updated_by = user
        obj.save()
        return obj

    @staticmethod
    def activate(org, user, pk):
        obj = WorkflowService.get(org, pk)
        if obj.status not in ('draft', 'inactive'):
            raise ValidationError('Only draft or inactive workflows can be activated.')
        obj.status = 'active'
        obj.updated_by = user
        obj.save()
        return obj

    @staticmethod
    def deactivate(org, user, pk):
        obj = WorkflowService.get(org, pk)
        if obj.status != 'active':
            raise ValidationError('Only active workflows can be deactivated.')
        obj.status = 'inactive'
        obj.updated_by = user
        obj.save()
        return obj

    @staticmethod
    def clone(org, user, pk):
        obj = WorkflowService.get(org, pk)
        return WorkflowDefinition.objects.create(
            organization=org,
            name=f'{obj.name} (Copy)',
            description=obj.description,
            status='draft',
            version=1,
            trigger_type=obj.trigger_type,
            trigger_entity_type=obj.trigger_entity_type,
            trigger_entity_id=obj.trigger_entity_id,
            trigger_conditions=obj.trigger_conditions,
            nodes=obj.nodes,
            edges=obj.edges,
            created_by=user,
            updated_by=user,
        )

    @staticmethod
    def delete(org, user, pk):
        obj = WorkflowService.get(org, pk)
        obj.is_deleted = True
        obj.updated_by = user
        obj.save()


class WorkflowInstanceService:
    @staticmethod
    def list(org, filters=None):
        qs = WorkflowInstance.objects.filter(organization=org).select_related('definition')
        if filters:
            if filters.get('status'):
                qs = qs.filter(status=filters['status'])
            if filters.get('definition'):
                qs = qs.filter(definition_id=filters['definition'])
        return qs

    @staticmethod
    def get(org, pk):
        return get_object_or_404(WorkflowInstance, id=pk, organization=org)

    @staticmethod
    def decide(org, user, pk, data):
        instance = WorkflowInstanceService.get(org, pk)
        decision = data.get('decision')
        comment = data.get('comment', '')
        node_id = data.get('node_id', instance.current_node_id)

        step = WorkflowStepLog.objects.filter(
            instance=instance, node_id=node_id, status='active'
        ).first()
        if not step:
            raise ValidationError('No active step found for this node.')

        step.status = 'completed'
        step.decision = decision
        step.comment = comment
        step.actor = user
        step.completed_at = timezone.now()
        step.save()

        if decision == 'approved':
            instance.status = 'completed'
        elif decision == 'rejected':
            instance.status = 'failed'

        instance.save()
        return instance
