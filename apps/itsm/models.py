import uuid
from django.db import models
from apps.users.models import User, Organization, Team


# ─── Category ─────────────────────────────────────────────────────────────────

class Category(models.Model):
    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='itsm_categories')
    parent       = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='subcategories')
    name         = models.CharField(max_length=255)
    description  = models.TextField(blank=True)
    icon         = models.CharField(max_length=50, blank=True)
    color        = models.CharField(max_length=20, default='#3B82F6')
    order        = models.IntegerField(default=0)
    is_active    = models.BooleanField(default=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)
    created_by   = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_itsm_categories')

    class Meta:
        db_table = 'itsm_category'
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


# ─── SLA Policy ───────────────────────────────────────────────────────────────

class SLAPolicy(models.Model):
    PRIORITY_CHOICES = [
        ('critical', 'Critical'), ('high', 'High'),
        ('medium', 'Medium'), ('low', 'Low'),
    ]

    id                   = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization         = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='sla_policies')
    name                 = models.CharField(max_length=255)
    priority             = models.CharField(max_length=20, choices=PRIORITY_CHOICES)
    response_time_hours  = models.DecimalField(max_digits=6, decimal_places=2)
    resolution_time_hours= models.DecimalField(max_digits=6, decimal_places=2)
    is_default           = models.BooleanField(default=False)
    is_active            = models.BooleanField(default=True)
    created_at           = models.DateTimeField(auto_now_add=True)
    updated_at           = models.DateTimeField(auto_now=True)
    created_by           = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_sla_policies')

    class Meta:
        db_table = 'itsm_sla_policy'
        ordering = ['priority']

    def __str__(self):
        return f'{self.name} ({self.priority})'


# ─── Ticket ───────────────────────────────────────────────────────────────────

class Ticket(models.Model):
    TYPE_CHOICES = [
        ('incident', 'Incident'), ('service_request', 'Service Request'),
    ]
    STATUS_CHOICES = [
        ('open', 'Open'), ('in_progress', 'In Progress'), ('pending', 'Pending'),
        ('on_hold', 'On Hold'), ('resolved', 'Resolved'), ('closed', 'Closed'),
    ]
    PRIORITY_CHOICES = [
        ('critical', 'Critical'), ('high', 'High'), ('medium', 'Medium'), ('low', 'Low'),
    ]
    CHANNEL_CHOICES = [
        ('web', 'Web'), ('email', 'Email'), ('phone', 'Phone'), ('chat', 'Chat'), ('api', 'API'),
    ]

    id            = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket_number = models.CharField(max_length=20, unique=True, blank=True)
    organization  = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='tickets')
    title         = models.CharField(max_length=500)
    description   = models.TextField(blank=True)
    type          = models.CharField(max_length=20, choices=TYPE_CHOICES, default='incident')
    status        = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    priority      = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    channel       = models.CharField(max_length=20, choices=CHANNEL_CHOICES, default='web')
    category      = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='tickets')
    submitter     = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='submitted_tickets')
    assignee      = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tickets')
    team          = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True, related_name='tickets')
    sla_policy    = models.ForeignKey(SLAPolicy, on_delete=models.SET_NULL, null=True, blank=True, related_name='tickets')
    estimated_duration_hours = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True,
        help_text="Expected hours to resolve. Auto-set from catalog item; overridable per ticket."
    )
    tags          = models.JSONField(default=list, blank=True)
    custom_fields = models.JSONField(default=dict, blank=True)
    due_at        = models.DateTimeField(null=True, blank=True)
    first_response_at = models.DateTimeField(null=True, blank=True)
    resolved_at   = models.DateTimeField(null=True, blank=True)
    closed_at     = models.DateTimeField(null=True, blank=True)
    is_deleted    = models.BooleanField(default=False)
    created_at    = models.DateTimeField(auto_now_add=True)
    updated_at    = models.DateTimeField(auto_now=True)
    created_by    = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_tickets')
    updated_by    = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_tickets')

    class Meta:
        db_table = 'itsm_ticket'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['organization', 'status'], name='ticket_org_status_idx'),
            models.Index(fields=['organization', 'assignee'], name='ticket_org_assignee_idx'),
            models.Index(fields=['organization', '-created_at'], name='ticket_org_created_idx'),
        ]

    def save(self, *args, **kwargs):
        if not self.ticket_number:
            last = Ticket.objects.filter(organization=self.organization).order_by('-created_at').first()
            seq = 1
            if last and last.ticket_number:
                try:
                    seq = int(last.ticket_number.split('-')[-1]) + 1
                except (ValueError, IndexError):
                    pass
            self.ticket_number = f'TKT-{seq:05d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.ticket_number}: {self.title}'


# ─── Ticket Comment ───────────────────────────────────────────────────────────

class TicketComment(models.Model):
    id          = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket      = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='comments')
    author      = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='ticket_comments')
    content     = models.TextField()
    is_internal = models.BooleanField(default=False)
    is_deleted  = models.BooleanField(default=False)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'itsm_ticket_comment'
        ordering = ['created_at']

    def __str__(self):
        return f'Comment on {self.ticket.ticket_number}'


# ─── Ticket Attachment ────────────────────────────────────────────────────────

class TicketAttachment(models.Model):
    id          = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket      = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='attachments')
    file_name   = models.CharField(max_length=500)
    file_url    = models.CharField(max_length=1000)
    file_size   = models.IntegerField(null=True, blank=True)
    mime_type   = models.CharField(max_length=100, blank=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='ticket_attachments')
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'itsm_ticket_attachment'
        ordering = ['created_at']

    def __str__(self):
        return self.file_name


# ─── SLA Breach ───────────────────────────────────────────────────────────────

class SLABreach(models.Model):
    BREACH_TYPE_CHOICES = [('response', 'Response'), ('resolution', 'Resolution')]

    id          = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket      = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='sla_breaches')
    policy      = models.ForeignKey(SLAPolicy, on_delete=models.SET_NULL, null=True, related_name='breaches')
    breach_type = models.CharField(max_length=20, choices=BREACH_TYPE_CHOICES)
    breached_at = models.DateTimeField()
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'itsm_sla_breach'

    def __str__(self):
        return f'{self.breach_type} breach on {self.ticket.ticket_number}'


# ─── Problem ──────────────────────────────────────────────────────────────────

class Problem(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'), ('investigating', 'Investigating'),
        ('known_error', 'Known Error'), ('resolved', 'Resolved'), ('closed', 'Closed'),
    ]
    PRIORITY_CHOICES = [
        ('critical', 'Critical'), ('high', 'High'), ('medium', 'Medium'), ('low', 'Low'),
    ]

    id               = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    problem_number   = models.CharField(max_length=20, unique=True, blank=True)
    organization     = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='problems')
    title            = models.CharField(max_length=500)
    description      = models.TextField(blank=True)
    status           = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    priority         = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    root_cause       = models.TextField(blank=True)
    workaround       = models.TextField(blank=True)
    resolution       = models.TextField(blank=True)
    assignee         = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_problems')
    team             = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True, related_name='problems')
    linked_tickets   = models.ManyToManyField(Ticket, blank=True, related_name='problems')
    tags             = models.JSONField(default=list, blank=True)
    is_deleted       = models.BooleanField(default=False)
    resolved_at      = models.DateTimeField(null=True, blank=True)
    created_at       = models.DateTimeField(auto_now_add=True)
    updated_at       = models.DateTimeField(auto_now=True)
    created_by       = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_problems')
    updated_by       = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_problems')

    class Meta:
        db_table = 'itsm_problem'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.problem_number:
            last = Problem.objects.filter(organization=self.organization).order_by('-created_at').first()
            seq = 1
            if last and last.problem_number:
                try:
                    seq = int(last.problem_number.split('-')[-1]) + 1
                except (ValueError, IndexError):
                    pass
            self.problem_number = f'PRB-{seq:05d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.problem_number}: {self.title}'


# ─── Change ───────────────────────────────────────────────────────────────────

class Change(models.Model):
    TYPE_CHOICES = [
        ('standard', 'Standard'), ('normal', 'Normal'), ('emergency', 'Emergency'),
    ]
    STATUS_CHOICES = [
        ('draft', 'Draft'), ('submitted', 'Submitted'), ('review', 'Under Review'),
        ('approved', 'Approved'), ('scheduled', 'Scheduled'), ('implementing', 'Implementing'),
        ('completed', 'Completed'), ('failed', 'Failed'), ('cancelled', 'Cancelled'),
    ]
    RISK_CHOICES = [('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('critical', 'Critical')]
    IMPACT_CHOICES = [('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('critical', 'Critical')]

    id              = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    change_number   = models.CharField(max_length=20, unique=True, blank=True)
    organization    = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='changes')
    title           = models.CharField(max_length=500)
    description     = models.TextField(blank=True)
    type            = models.CharField(max_length=20, choices=TYPE_CHOICES, default='normal')
    status          = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    risk            = models.CharField(max_length=20, choices=RISK_CHOICES, default='medium')
    impact          = models.CharField(max_length=20, choices=IMPACT_CHOICES, default='medium')
    justification   = models.TextField(blank=True)
    implementation_plan = models.TextField(blank=True)
    rollback_plan   = models.TextField(blank=True)
    test_plan       = models.TextField(blank=True)
    planned_start   = models.DateTimeField(null=True, blank=True)
    planned_end     = models.DateTimeField(null=True, blank=True)
    actual_start    = models.DateTimeField(null=True, blank=True)
    actual_end      = models.DateTimeField(null=True, blank=True)
    assignee        = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_changes')
    team            = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True, related_name='changes')
    linked_tickets  = models.ManyToManyField(Ticket, blank=True, related_name='changes')
    tags            = models.JSONField(default=list, blank=True)
    is_deleted      = models.BooleanField(default=False)
    created_at      = models.DateTimeField(auto_now_add=True)
    updated_at      = models.DateTimeField(auto_now=True)
    created_by      = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_changes')
    updated_by      = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_changes')

    class Meta:
        db_table = 'itsm_change'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.change_number:
            last = Change.objects.filter(organization=self.organization).order_by('-created_at').first()
            seq = 1
            if last and last.change_number:
                try:
                    seq = int(last.change_number.split('-')[-1]) + 1
                except (ValueError, IndexError):
                    pass
            self.change_number = f'CHG-{seq:05d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.change_number}: {self.title}'


# ─── Change Approval ──────────────────────────────────────────────────────────

class ChangeApproval(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected'),
    ]

    id          = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    change      = models.ForeignKey(Change, on_delete=models.CASCADE, related_name='approvals')
    approver    = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='change_approvals')
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    comment     = models.TextField(blank=True)
    order       = models.IntegerField(default=0)
    decided_at  = models.DateTimeField(null=True, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'itsm_change_approval'
        ordering = ['order', 'created_at']

    def __str__(self):
        return f'Approval by {self.approver} on {self.change.change_number}'


# ─── Release ──────────────────────────────────────────────────────────────────

class Release(models.Model):
    STATUS_CHOICES = [
        ('planning', 'Planning'), ('scheduled', 'Scheduled'), ('deploying', 'Deploying'),
        ('deployed', 'Deployed'), ('failed', 'Failed'), ('cancelled', 'Cancelled'),
    ]

    id              = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    release_number  = models.CharField(max_length=20, unique=True, blank=True)
    organization    = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='releases')
    title           = models.CharField(max_length=500)
    description     = models.TextField(blank=True)
    version         = models.CharField(max_length=50, blank=True)
    status          = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planning')
    planned_date    = models.DateField(null=True, blank=True)
    actual_date     = models.DateField(null=True, blank=True)
    linked_changes  = models.ManyToManyField(Change, blank=True, related_name='releases')
    assignee        = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_releases')
    tags            = models.JSONField(default=list, blank=True)
    notes           = models.TextField(blank=True)
    is_deleted      = models.BooleanField(default=False)
    created_at      = models.DateTimeField(auto_now_add=True)
    updated_at      = models.DateTimeField(auto_now=True)
    created_by      = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_releases')
    updated_by      = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_releases')

    class Meta:
        db_table = 'itsm_release'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.release_number:
            last = Release.objects.filter(organization=self.organization).order_by('-created_at').first()
            seq = 1
            if last and last.release_number:
                try:
                    seq = int(last.release_number.split('-')[-1]) + 1
                except (ValueError, IndexError):
                    pass
            self.release_number = f'REL-{seq:05d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.release_number}: {self.title}'


# ─── Service Catalog Item ─────────────────────────────────────────────────────

class ServiceCatalogItem(models.Model):
    id                   = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization         = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='catalog_items')
    category             = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='catalog_items')
    name                 = models.CharField(max_length=255)
    description          = models.TextField(blank=True)
    icon                 = models.CharField(max_length=50, blank=True)
    price                = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    currency             = models.CharField(max_length=10, default='USD')
    approval_required    = models.BooleanField(default=False)
    fulfillment_time_hours = models.IntegerField(null=True, blank=True)
    sla_policy           = models.ForeignKey(SLAPolicy, on_delete=models.SET_NULL, null=True, blank=True, related_name='catalog_items')
    form_schema          = models.JSONField(default=dict, blank=True)
    is_active            = models.BooleanField(default=True)
    order                = models.IntegerField(default=0)
    created_at           = models.DateTimeField(auto_now_add=True)
    updated_at           = models.DateTimeField(auto_now=True)
    created_by           = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_catalog_items')

    class Meta:
        db_table = 'itsm_service_catalog_item'
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


# ─── Service Request ──────────────────────────────────────────────────────────

class ServiceRequest(models.Model):
    id            = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket        = models.OneToOneField(Ticket, on_delete=models.CASCADE, related_name='service_request')
    catalog_item  = models.ForeignKey(ServiceCatalogItem, on_delete=models.SET_NULL, null=True, blank=True, related_name='requests')
    requested_for = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='service_requests_for')
    form_data     = models.JSONField(default=dict, blank=True)
    created_at    = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'itsm_service_request'

    def __str__(self):
        return f'SR: {self.ticket.ticket_number}'


# ─── Asset ────────────────────────────────────────────────────────────────────

class Asset(models.Model):
    TYPE_CHOICES = [
        ('hardware', 'Hardware'), ('software', 'Software'), ('network', 'Network'),
        ('peripheral', 'Peripheral'), ('other', 'Other'),
    ]
    STATUS_CHOICES = [
        ('in_use', 'In Use'), ('available', 'Available'), ('in_repair', 'In Repair'),
        ('retired', 'Retired'), ('lost', 'Lost'),
    ]

    id               = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization     = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='assets')
    name             = models.CharField(max_length=255)
    asset_tag        = models.CharField(max_length=100, blank=True)
    type             = models.CharField(max_length=20, choices=TYPE_CHOICES, default='hardware')
    status           = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    manufacturer     = models.CharField(max_length=255, blank=True)
    model            = models.CharField(max_length=255, blank=True)
    serial_number    = models.CharField(max_length=255, blank=True)
    assigned_to      = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_assets')
    location         = models.CharField(max_length=255, blank=True)
    department       = models.CharField(max_length=255, blank=True)
    purchased_date   = models.DateField(null=True, blank=True)
    warranty_expiry  = models.DateField(null=True, blank=True)
    purchase_price   = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    depreciation_rate= models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    notes            = models.TextField(blank=True)
    tags             = models.JSONField(default=list, blank=True)
    custom_fields    = models.JSONField(default=dict, blank=True)
    is_deleted       = models.BooleanField(default=False)
    created_at       = models.DateTimeField(auto_now_add=True)
    updated_at       = models.DateTimeField(auto_now=True)
    created_by       = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_assets')
    updated_by       = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_assets')

    class Meta:
        db_table = 'itsm_asset'
        ordering = ['name']
        indexes = [
            models.Index(fields=['organization', 'status'], name='asset_org_status_idx'),
            models.Index(fields=['organization', 'type'], name='asset_org_type_idx'),
        ]

    def __str__(self):
        return f'{self.asset_tag or self.name}'


# ─── Assignment Rule ──────────────────────────────────────────────────────────

class AssignmentRule(models.Model):
    id          = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization= models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='assignment_rules')
    name        = models.CharField(max_length=255)
    conditions  = models.JSONField(default=list)
    assignee    = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assignment_rules')
    team        = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True, related_name='assignment_rules')
    priority    = models.IntegerField(default=0)
    is_active   = models.BooleanField(default=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)
    created_by  = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_assignment_rules')

    class Meta:
        db_table = 'itsm_assignment_rule'
        ordering = ['priority']

    def __str__(self):
        return self.name
