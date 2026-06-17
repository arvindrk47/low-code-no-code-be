import uuid
from django.db import models
from apps.users.models import User, Organization


# ─── Account ──────────────────────────────────────────────────────────────────

class Account(models.Model):
    INDUSTRY_CHOICES = [
        ('technology', 'Technology'), ('finance', 'Finance'),
        ('healthcare', 'Healthcare'), ('retail', 'Retail'),
        ('manufacturing', 'Manufacturing'), ('education', 'Education'),
        ('other', 'Other'),
    ]
    SIZE_CHOICES = [
        ('1_10', '1–10'), ('11_50', '11–50'), ('51_200', '51–200'),
        ('201_1000', '201–1000'), ('1000_plus', '1000+'),
    ]
    TYPE_CHOICES = [
        ('customer', 'Customer'), ('prospect', 'Prospect'),
        ('partner', 'Partner'), ('vendor', 'Vendor'),
    ]

    id              = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization    = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='crm_accounts')
    owner           = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='owned_crm_accounts')
    name            = models.CharField(max_length=255)
    industry        = models.CharField(max_length=50, choices=INDUSTRY_CHOICES, blank=True)
    account_type    = models.CharField(max_length=20, choices=TYPE_CHOICES, default='prospect')
    size            = models.CharField(max_length=20, choices=SIZE_CHOICES, blank=True)
    website         = models.URLField(blank=True)
    email           = models.EmailField(blank=True)
    phone           = models.CharField(max_length=20, blank=True)
    annual_revenue  = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    address         = models.JSONField(default=dict, blank=True)
    parent_account  = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='subsidiaries')
    tags            = models.JSONField(default=list, blank=True)
    notes           = models.TextField(blank=True)
    is_deleted      = models.BooleanField(default=False)
    created_at      = models.DateTimeField(auto_now_add=True)
    updated_at      = models.DateTimeField(auto_now=True)
    created_by      = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_crm_accounts')
    updated_by      = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_crm_accounts')

    class Meta:
        db_table = 'crm_account'

    def __str__(self):
        return self.name


# ─── Contact ──────────────────────────────────────────────────────────────────

class Contact(models.Model):
    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='crm_contacts')
    account      = models.ForeignKey(Account, on_delete=models.SET_NULL, null=True, blank=True, related_name='contacts')
    owner        = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='owned_crm_contacts')
    first_name   = models.CharField(max_length=150)
    last_name    = models.CharField(max_length=150, blank=True)
    email        = models.EmailField(blank=True)
    phone        = models.CharField(max_length=20, blank=True)
    mobile       = models.CharField(max_length=20, blank=True)
    title        = models.CharField(max_length=255, blank=True)
    department   = models.CharField(max_length=255, blank=True)
    source       = models.CharField(max_length=50, blank=True)
    address      = models.JSONField(default=dict, blank=True)
    social       = models.JSONField(default=dict, blank=True)
    do_not_contact = models.BooleanField(default=False)
    tags         = models.JSONField(default=list, blank=True)
    notes        = models.TextField(blank=True)
    is_deleted   = models.BooleanField(default=False)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)
    created_by   = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_crm_contacts')
    updated_by   = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_crm_contacts')

    class Meta:
        db_table = 'crm_contact'

    def get_full_name(self):
        return f'{self.first_name} {self.last_name}'.strip()

    def __str__(self):
        return self.get_full_name()


# ─── Pipeline ─────────────────────────────────────────────────────────────────

class Pipeline(models.Model):
    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='crm_pipelines')
    name         = models.CharField(max_length=255)
    is_default   = models.BooleanField(default=False)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'crm_pipeline'

    def __str__(self):
        return self.name


class PipelineStage(models.Model):
    id          = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    pipeline    = models.ForeignKey(Pipeline, on_delete=models.CASCADE, related_name='stages')
    name        = models.CharField(max_length=100)
    order       = models.IntegerField(default=0)
    probability = models.IntegerField(default=0)
    color       = models.CharField(max_length=20, default='#94A3B8')
    is_won      = models.BooleanField(default=False)
    is_lost     = models.BooleanField(default=False)

    class Meta:
        db_table = 'crm_pipeline_stage'
        ordering = ['order']

    def __str__(self):
        return f'{self.pipeline.name} — {self.name}'


# ─── Lead ─────────────────────────────────────────────────────────────────────

class Lead(models.Model):
    STATUS_CHOICES = [
        ('new', 'New'), ('contacted', 'Contacted'), ('qualified', 'Qualified'),
        ('converted', 'Converted'), ('disqualified', 'Disqualified'),
    ]
    SOURCE_CHOICES = [
        ('web_form', 'Web Form'), ('linkedin', 'LinkedIn'), ('referral', 'Referral'),
        ('cold_email', 'Cold Email'), ('event', 'Event'), ('webinar', 'Webinar'), ('other', 'Other'),
    ]

    id                   = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization         = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='crm_leads')
    owner                = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='owned_crm_leads')
    first_name           = models.CharField(max_length=150)
    last_name            = models.CharField(max_length=150, blank=True)
    email                = models.EmailField(blank=True)
    phone                = models.CharField(max_length=20, blank=True)
    company              = models.CharField(max_length=255, blank=True)
    title                = models.CharField(max_length=255, blank=True)
    source               = models.CharField(max_length=50, choices=SOURCE_CHOICES, default='other')
    status               = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    score                = models.IntegerField(default=50)
    notes                = models.TextField(blank=True)
    tags                 = models.JSONField(default=list, blank=True)
    converted_at         = models.DateTimeField(null=True, blank=True)
    converted_to_contact = models.ForeignKey(Contact, on_delete=models.SET_NULL, null=True, blank=True, related_name='converted_from_leads')
    converted_to_deal    = models.ForeignKey('Deal', on_delete=models.SET_NULL, null=True, blank=True, related_name='converted_from_leads')
    is_deleted           = models.BooleanField(default=False)
    created_at           = models.DateTimeField(auto_now_add=True)
    updated_at           = models.DateTimeField(auto_now=True)
    created_by           = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_crm_leads')
    updated_by           = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_crm_leads')

    class Meta:
        db_table = 'crm_lead'

    def get_full_name(self):
        return f'{self.first_name} {self.last_name}'.strip()

    def __str__(self):
        return self.get_full_name()


# ─── Deal ─────────────────────────────────────────────────────────────────────

class Deal(models.Model):
    id                   = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization         = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='crm_deals')
    name                 = models.CharField(max_length=255)
    account              = models.ForeignKey(Account, on_delete=models.SET_NULL, null=True, blank=True, related_name='deals')
    contact              = models.ForeignKey(Contact, on_delete=models.SET_NULL, null=True, blank=True, related_name='deals')
    owner                = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='owned_crm_deals')
    pipeline             = models.ForeignKey(Pipeline, on_delete=models.SET_NULL, null=True, blank=True, related_name='deals')
    stage                = models.ForeignKey(PipelineStage, on_delete=models.SET_NULL, null=True, blank=True, related_name='deals')
    amount               = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    currency             = models.CharField(max_length=10, default='USD')
    probability          = models.IntegerField(default=20)
    expected_close_date  = models.DateField(null=True, blank=True)
    actual_close_date    = models.DateField(null=True, blank=True)
    source               = models.CharField(max_length=50, blank=True)
    description          = models.TextField(blank=True)
    lost_reason          = models.TextField(blank=True)
    tags                 = models.JSONField(default=list, blank=True)
    is_deleted           = models.BooleanField(default=False)
    created_at           = models.DateTimeField(auto_now_add=True)
    updated_at           = models.DateTimeField(auto_now=True)
    created_by           = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_crm_deals')
    updated_by           = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_crm_deals')

    class Meta:
        db_table = 'crm_deal'

    def __str__(self):
        return self.name


# ─── Activity ─────────────────────────────────────────────────────────────────

class Activity(models.Model):
    TYPE_CHOICES = [
        ('call', 'Call'), ('email', 'Email'), ('meeting', 'Meeting'),
        ('note', 'Note'), ('task', 'Task'),
    ]
    STATUS_CHOICES = [
        ('planned', 'Planned'), ('completed', 'Completed'), ('cancelled', 'Cancelled'),
    ]
    DIRECTION_CHOICES = [('inbound', 'Inbound'), ('outbound', 'Outbound')]

    id               = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization     = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='crm_activities')
    type             = models.CharField(max_length=20, choices=TYPE_CHOICES)
    subject          = models.CharField(max_length=500)
    notes            = models.TextField(blank=True)
    status           = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planned')
    due_date         = models.DateTimeField(null=True, blank=True)
    duration_minutes = models.IntegerField(null=True, blank=True)
    outcome          = models.TextField(blank=True)
    direction        = models.CharField(max_length=10, choices=DIRECTION_CHOICES, default='outbound')
    owner            = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='crm_activities')
    lead             = models.ForeignKey(Lead, on_delete=models.SET_NULL, null=True, blank=True, related_name='activities')
    contact          = models.ForeignKey(Contact, on_delete=models.SET_NULL, null=True, blank=True, related_name='activities')
    account          = models.ForeignKey(Account, on_delete=models.SET_NULL, null=True, blank=True, related_name='activities')
    deal             = models.ForeignKey(Deal, on_delete=models.SET_NULL, null=True, blank=True, related_name='activities')
    is_deleted       = models.BooleanField(default=False)
    created_at       = models.DateTimeField(auto_now_add=True)
    updated_at       = models.DateTimeField(auto_now=True)
    created_by       = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_crm_activities')
    updated_by       = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_crm_activities')

    class Meta:
        db_table = 'crm_activity'

    def __str__(self):
        return f'{self.type}: {self.subject}'


# ─── Product ──────────────────────────────────────────────────────────────────

class Product(models.Model):
    BILLING_CHOICES = [
        ('one_time', 'One Time'), ('monthly', 'Monthly'), ('annual', 'Annual'),
    ]

    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='crm_products')
    name         = models.CharField(max_length=255)
    code         = models.CharField(max_length=100, blank=True)
    description  = models.TextField(blank=True)
    category     = models.CharField(max_length=100, blank=True)
    unit_price   = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    currency     = models.CharField(max_length=10, default='USD')
    billing_type = models.CharField(max_length=20, choices=BILLING_CHOICES, default='one_time')
    is_active    = models.BooleanField(default=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)
    created_by   = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_crm_products')
    updated_by   = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_crm_products')

    class Meta:
        db_table = 'crm_product'

    def __str__(self):
        return self.name


# ─── Quote ────────────────────────────────────────────────────────────────────

class Quote(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'), ('sent', 'Sent'), ('accepted', 'Accepted'),
        ('rejected', 'Rejected'), ('expired', 'Expired'),
    ]
    DISCOUNT_TYPE_CHOICES = [('percent', 'Percent'), ('amount', 'Amount')]

    id             = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization   = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='crm_quotes')
    deal           = models.ForeignKey(Deal, on_delete=models.SET_NULL, null=True, blank=True, related_name='quotes')
    contact        = models.ForeignKey(Contact, on_delete=models.SET_NULL, null=True, blank=True, related_name='quotes')
    title          = models.CharField(max_length=255)
    quote_number   = models.CharField(max_length=50, unique=True)
    status         = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    valid_until    = models.DateField(null=True, blank=True)
    discount_type  = models.CharField(max_length=10, choices=DISCOUNT_TYPE_CHOICES, default='percent')
    discount_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_rate       = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    subtotal       = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total          = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    notes          = models.TextField(blank=True)
    terms          = models.TextField(blank=True)
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)
    created_by     = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_crm_quotes')
    updated_by     = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_crm_quotes')

    class Meta:
        db_table = 'crm_quote'

    def __str__(self):
        return f'{self.quote_number} — {self.title}'


class QuoteLineItem(models.Model):
    id         = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quote      = models.ForeignKey(Quote, on_delete=models.CASCADE, related_name='line_items')
    product    = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    name       = models.CharField(max_length=255)
    description= models.TextField(blank=True)
    quantity   = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount   = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total      = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    sort_order = models.IntegerField(default=0)

    class Meta:
        db_table = 'crm_quote_line_item'
        ordering = ['sort_order']

    def __str__(self):
        return f'{self.quote.quote_number} — {self.name}'
