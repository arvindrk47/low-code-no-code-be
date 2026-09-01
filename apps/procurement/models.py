import uuid
import random
from django.db import models
from apps.users.models import User, Organization


class Vendor(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('blacklisted', 'Blacklisted'),
        ('pending_approval', 'Pending Approval'),
    ]
    CATEGORY_CHOICES = [
        ('it', 'IT'),
        ('facilities', 'Facilities'),
        ('hr', 'HR'),
        ('marketing', 'Marketing'),
        ('operations', 'Operations'),
        ('logistics', 'Logistics'),
        ('consulting', 'Consulting'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='vendors')
    name = models.CharField(max_length=500)
    code = models.CharField(max_length=20, blank=True)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='other')
    contact_name = models.CharField(max_length=255, blank=True)
    contact_email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    address = models.TextField(blank=True)
    website = models.URLField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0)
    payment_terms = models.CharField(max_length=100, blank=True)
    tax_id = models.CharField(max_length=50, blank=True)
    notes = models.TextField(blank=True)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_vendors')

    class Meta:
        db_table = 'procurement_vendor'
        ordering = ['name']

    def __str__(self):
        return self.name


class PurchaseRequisition(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('ordered', 'Ordered'),
        ('received', 'Received'),
        ('cancelled', 'Cancelled'),
    ]
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    pr_number = models.CharField(max_length=20, blank=True, unique=True)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='purchase_requisitions')
    requester = models.ForeignKey(User, on_delete=models.CASCADE, related_name='requisitions')
    approver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_requisitions')
    title = models.CharField(max_length=500)
    department = models.CharField(max_length=100, blank=True)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    items = models.JSONField(default=list)
    estimated_total = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    currency = models.CharField(max_length=3, default='USD')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    required_by_date = models.DateField(null=True, blank=True)
    justification = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.pr_number:
            self.pr_number = 'PR-' + str(random.randint(10000, 99999))
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'procurement_purchase_requisition'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.pr_number} - {self.title}'


class PurchaseOrder(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('sent', 'Sent to Vendor'),
        ('confirmed', 'Confirmed'),
        ('partially_received', 'Partially Received'),
        ('delivered', 'Delivered'),
        ('closed', 'Closed'),
        ('cancelled', 'Cancelled'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    po_number = models.CharField(max_length=20, blank=True, unique=True)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='purchase_orders')
    requisition = models.ForeignKey(PurchaseRequisition, on_delete=models.SET_NULL, null=True, blank=True, related_name='purchase_orders')
    vendor = models.ForeignKey(Vendor, on_delete=models.SET_NULL, null=True, blank=True, related_name='purchase_orders')
    items = models.JSONField(default=list)
    total_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    currency = models.CharField(max_length=3, default='USD')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='draft')
    delivery_date = models.DateField(null=True, blank=True)
    payment_terms = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_pos')

    def save(self, *args, **kwargs):
        if not self.po_number:
            self.po_number = 'PO-' + str(random.randint(10000, 99999))
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'procurement_purchase_order'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.po_number}'


class Budget(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='budgets')
    department = models.CharField(max_length=100)
    fiscal_year = models.IntegerField()
    total_budget = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    allocated = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    spent = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    currency = models.CharField(max_length=3, default='USD')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_budgets')

    class Meta:
        db_table = 'procurement_budget'
        ordering = ['-fiscal_year', 'department']
        unique_together = [('organization', 'department', 'fiscal_year')]

    def __str__(self):
        return f'{self.department} - FY{self.fiscal_year}'


class BudgetLineItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    budget = models.ForeignKey(Budget, on_delete=models.CASCADE, related_name='line_items')
    category = models.CharField(max_length=100)
    allocated = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    spent = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    month = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'procurement_budget_line_item'

    def __str__(self):
        return f'{self.budget.department} - {self.category} - Month {self.month}'
