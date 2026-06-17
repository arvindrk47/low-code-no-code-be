import uuid
from django.db import models
from apps.users.models import User, Organization


class Dashboard(models.Model):
    VISIBILITY_PRIVATE = 'private'
    VISIBILITY_TEAM = 'team'
    VISIBILITY_PUBLIC = 'public'
    VISIBILITY_CHOICES = [
        (VISIBILITY_PRIVATE, 'Private'),
        (VISIBILITY_TEAM, 'Team'),
        (VISIBILITY_PUBLIC, 'Public'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='dashboards')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    visibility = models.CharField(max_length=10, choices=VISIBILITY_CHOICES, default=VISIBILITY_PRIVATE)
    is_published = models.BooleanField(default=False)
    layout_cols = models.PositiveSmallIntegerField(default=3)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='created_dashboards',
    )
    updated_by = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='updated_dashboards',
    )

    class Meta:
        db_table = 'dashboards_dashboard'
        ordering = ['-updated_at']
        indexes = [
            # Covers the common list query: filter by org, order by updated_at
            models.Index(fields=['organization', '-updated_at'], name='dashboard_org_updated_idx'),
            # Covers published dashboard lookups
            models.Index(fields=['organization', 'is_published'], name='dashboard_org_published_idx'),
        ]

    def __str__(self):
        return self.name


class DashboardWidget(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    dashboard = models.ForeignKey(Dashboard, on_delete=models.CASCADE, related_name='widgets')
    widget_type = models.CharField(max_length=50)
    title = models.CharField(max_length=255)
    position = models.PositiveIntegerField(default=0)
    width = models.PositiveSmallIntegerField(default=1)
    color = models.CharField(max_length=20, default='blue')
    # Stores widget settings: value, suffix, trend, trendUp, goal, dataLabel, subtitle, columns
    config = models.JSONField(default=dict)
    # Stores chart data: {labels, series} | {items} | {points} | {columns, rows}
    chart_data = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'dashboards_widget'
        ordering = ['position']
        indexes = [
            # Covers the prefetch query: filter by dashboard, order by position
            models.Index(fields=['dashboard', 'position'], name='widget_dashboard_pos_idx'),
        ]

    def __str__(self):
        return f'{self.widget_type}: {self.title}'
