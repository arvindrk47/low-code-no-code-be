import uuid
import random
from django.db import models
from apps.users.models import User, Organization


class HRLeaveType(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='leave_types')
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20)
    days_per_year = models.IntegerField(default=0)
    is_paid = models.BooleanField(default=True)
    requires_approval = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'hr_leave_type'
        unique_together = [('organization', 'code')]

    def __str__(self):
        return self.name


class HRLeaveRequest(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='leave_requests')
    leave_type = models.ForeignKey(HRLeaveType, on_delete=models.SET_NULL, null=True, related_name='requests')
    requested_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='leave_requests')
    approver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='leave_approvals')
    start_date = models.DateField()
    end_date = models.DateField()
    days = models.DecimalField(max_digits=5, decimal_places=1, default=1)
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    approver_comment = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'hr_leave_request'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.requested_by} - {self.leave_type} ({self.start_date})'


class HRExpenseClaim(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('paid', 'Paid'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='expense_claims')
    submitted_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='expense_claims')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_expenses')
    claim_number = models.CharField(max_length=20, blank=True, unique=True)
    title = models.CharField(max_length=500)
    description = models.TextField(blank=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    currency = models.CharField(max_length=3, default='USD')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    submission_date = models.DateField(null=True, blank=True)
    approved_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.claim_number:
            self.claim_number = 'EXP-' + str(random.randint(10000, 99999))
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'hr_expense_claim'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.claim_number} - {self.title}'


class HRExpenseItem(models.Model):
    CATEGORY_CHOICES = [
        ('travel', 'Travel'),
        ('meals', 'Meals'),
        ('accommodation', 'Accommodation'),
        ('equipment', 'Equipment'),
        ('training', 'Training'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    claim = models.ForeignKey(HRExpenseClaim, on_delete=models.CASCADE, related_name='items')
    description = models.CharField(max_length=500)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='other')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    expense_date = models.DateField()
    receipt_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'hr_expense_item'

    def __str__(self):
        return f'{self.description} - {self.amount}'


class HRCase(models.Model):
    TYPE_CHOICES = [
        ('grievance', 'Grievance'),
        ('disciplinary', 'Disciplinary'),
        ('performance', 'Performance'),
        ('wellbeing', 'Wellbeing'),
        ('other', 'Other'),
    ]
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('in_review', 'In Review'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    case_number = models.CharField(max_length=20, blank=True, unique=True)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='hr_cases')
    raised_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='raised_hr_cases')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_hr_cases')
    case_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='other')
    subject = models.CharField(max_length=500)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    confidential = models.BooleanField(default=False)
    resolution = models.TextField(blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.case_number:
            self.case_number = 'HRC-' + str(random.randint(10000, 99999))
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'hr_case'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.case_number} - {self.subject}'
