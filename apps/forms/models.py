import uuid
import random
from django.db import models
from django.utils.text import slugify
from apps.users.models import User, Organization


class FormDefinition(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ]

    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='form_definitions')
    name         = models.CharField(max_length=500)
    description  = models.TextField(blank=True)
    slug         = models.SlugField(max_length=200)
    fields       = models.JSONField(default=list, blank=True)
    settings     = models.JSONField(default=dict, blank=True)
    status       = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    version      = models.IntegerField(default=1)
    is_deleted   = models.BooleanField(default=False)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)
    created_by   = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_form_definitions')
    updated_by   = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_form_definitions')

    class Meta:
        db_table = 'form_definition'
        unique_together = [('organization', 'slug')]
        ordering = ['-updated_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)
            self.slug = base
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class FormSubmission(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    id               = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    form             = models.ForeignKey(FormDefinition, on_delete=models.CASCADE, related_name='submissions')
    organization     = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='form_submissions')
    reference_number = models.CharField(max_length=20, blank=True)
    data             = models.JSONField(default=dict)
    status           = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    submitted_by     = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='form_submissions')
    submitted_at     = models.DateTimeField(auto_now_add=True)
    ip_address       = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        db_table = 'form_submission'
        ordering = ['-submitted_at']

    def save(self, *args, **kwargs):
        if not self.reference_number:
            self.reference_number = f'REF-{random.randint(10000, 99999)}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.reference_number} — {self.form.name}'
