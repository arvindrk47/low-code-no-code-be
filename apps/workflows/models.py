import uuid
from django.db import models
from apps.users.models import User, Organization


class WorkflowDefinition(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('archived', 'Archived'),
    ]
    TRIGGER_CHOICES = [
        ('manual', 'Manual'),
        ('form_submit', 'Form Submit'),
        ('record_created', 'Record Created'),
        ('field_changed', 'Field Changed'),
    ]

    id                   = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization         = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='workflow_definitions')
    name                 = models.CharField(max_length=255)
    description          = models.TextField(blank=True)
    status               = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    version              = models.IntegerField(default=1)
    trigger_type         = models.CharField(max_length=30, choices=TRIGGER_CHOICES, default='manual')
    trigger_entity_type  = models.CharField(max_length=100, blank=True)
    trigger_entity_id    = models.UUIDField(null=True, blank=True)
    trigger_conditions   = models.JSONField(default=dict)
    nodes                = models.JSONField(default=list)
    edges                = models.JSONField(default=list)
    is_deleted           = models.BooleanField(default=False)
    created_at           = models.DateTimeField(auto_now_add=True)
    updated_at           = models.DateTimeField(auto_now=True)
    created_by           = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_workflow_definitions')
    updated_by           = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_workflow_definitions')

    class Meta:
        db_table = 'workflow_definition'
        ordering = ['-updated_at']

    def __str__(self):
        return f'{self.name} (v{self.version})'


class WorkflowInstance(models.Model):
    STATUS_CHOICES = [
        ('running', 'Running'),
        ('waiting', 'Waiting'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]

    id                 = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    definition         = models.ForeignKey(WorkflowDefinition, on_delete=models.PROTECT, related_name='instances')
    definition_version = models.IntegerField()
    organization       = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='workflow_instances')
    status             = models.CharField(max_length=20, choices=STATUS_CHOICES, default='running')
    current_node_id    = models.CharField(max_length=100, blank=True)
    entity_type        = models.CharField(max_length=100)
    entity_id          = models.UUIDField()
    started_by         = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='started_workflow_instances')
    started_at         = models.DateTimeField(auto_now_add=True)
    completed_at       = models.DateTimeField(null=True, blank=True)
    created_at         = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'workflow_instance'
        ordering = ['-started_at']

    def __str__(self):
        return f'{self.definition.name} #{self.id}'


class WorkflowStepLog(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('skipped', 'Skipped'),
    ]
    DECISION_CHOICES = [
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('sent_back', 'Sent Back'),
    ]

    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    instance     = models.ForeignKey(WorkflowInstance, on_delete=models.CASCADE, related_name='steps')
    node_id      = models.CharField(max_length=100)
    node_type    = models.CharField(max_length=100)
    node_label   = models.CharField(max_length=255)
    status       = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    actor        = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='workflow_step_actions')
    decision     = models.CharField(max_length=20, choices=DECISION_CHOICES, blank=True)
    comment      = models.TextField(blank=True)
    started_at   = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'workflow_step_log'
        ordering = ['created_at']

    def __str__(self):
        return f'{self.node_label} ({self.status})'
