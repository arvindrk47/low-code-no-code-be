from django.db import transaction
from django.db.models import Count, Prefetch
from rest_framework.exceptions import NotFound
from .models import Dashboard, DashboardWidget


class DashboardService:

    # ─── Queries ──────────────────────────────────────────────────────────────

    @staticmethod
    def list_dashboards(organization):
        """
        1 query: dashboards filtered by org, with widget count annotated
        and creator name resolved via select_related (no N+1).
        """
        return (
            Dashboard.objects
            .filter(organization=organization)
            .select_related('created_by')
            .annotate(widget_count=Count('widgets'))
            .order_by('-updated_at')
        )

    @staticmethod
    def get_dashboard(dashboard_id, organization):
        """
        2 queries: dashboard row (with creator/updater) + widgets ordered
        by position via prefetch. Raises NotFound if absent or wrong org.
        """
        try:
            return (
                Dashboard.objects
                .filter(pk=dashboard_id, organization=organization)
                .select_related('created_by', 'updated_by')
                .prefetch_related(
                    Prefetch(
                        'widgets',
                        queryset=DashboardWidget.objects.order_by('position'),
                    )
                )
                .get()
            )
        except Dashboard.DoesNotExist:
            raise NotFound('Dashboard not found.')

    # ─── Mutations ────────────────────────────────────────────────────────────

    @staticmethod
    def create_dashboard(organization, user, data):
        """1 INSERT query."""
        return Dashboard.objects.create(
            organization=organization,
            name=data['name'],
            description=data.get('description', ''),
            visibility=data.get('visibility', Dashboard.VISIBILITY_PRIVATE),
            created_by=user,
            updated_by=user,
        )

    @staticmethod
    def update_dashboard(dashboard, user, data):
        """
        1 UPDATE query touching only changed columns via update_fields.
        """
        changed = []
        for field in ('name', 'description', 'visibility'):
            if field in data:
                setattr(dashboard, field, data[field])
                changed.append(field)

        if not changed:
            return dashboard

        dashboard.updated_by = user
        dashboard.save(update_fields=[*changed, 'updated_by', 'updated_at'])
        return dashboard

    @staticmethod
    @transaction.atomic
    def save_widgets(dashboard, user, name, widgets_data):
        """
        3 queries inside 1 atomic transaction:
          1. UPDATE dashboard name/updated_by (update_fields — partial update)
          2. DELETE all existing widgets for this dashboard (single DELETE)
          3. INSERT all new widgets via bulk_create (single INSERT)
        """
        if name is not None:
            dashboard.name = name
        dashboard.updated_by = user
        update_fields = ['updated_by', 'updated_at']
        if name is not None:
            update_fields.append('name')
        dashboard.save(update_fields=update_fields)

        DashboardWidget.objects.filter(dashboard=dashboard).delete()

        if widgets_data:
            DashboardWidget.objects.bulk_create([
                DashboardWidget(
                    dashboard=dashboard,
                    widget_type=w['widget_type'],
                    title=w['title'],
                    position=w['position'],
                    width=w['width'],
                    color=w.get('color', 'blue'),
                    config=w.get('config') or {},
                    chart_data=w.get('chart_data'),
                )
                for w in widgets_data
            ])

        return dashboard

    @staticmethod
    def toggle_publish(dashboard, user):
        """1 UPDATE query on is_published only."""
        dashboard.is_published = not dashboard.is_published
        dashboard.updated_by = user
        dashboard.save(update_fields=['is_published', 'updated_by', 'updated_at'])
        return dashboard

    @staticmethod
    @transaction.atomic
    def duplicate_dashboard(dashboard, user):
        """
        3 queries:
          1. SELECT widgets for source dashboard (already prefetched in view)
          2. INSERT new Dashboard row
          3. bulk_create new widgets
        """
        source_widgets = list(dashboard.widgets.order_by('position'))

        new_dashboard = Dashboard.objects.create(
            organization=dashboard.organization,
            name=f'{dashboard.name} (Copy)',
            description=dashboard.description,
            visibility=Dashboard.VISIBILITY_PRIVATE,
            created_by=user,
            updated_by=user,
        )

        if source_widgets:
            DashboardWidget.objects.bulk_create([
                DashboardWidget(
                    dashboard=new_dashboard,
                    widget_type=w.widget_type,
                    title=w.title,
                    position=w.position,
                    width=w.width,
                    color=w.color,
                    config=w.config,
                    chart_data=w.chart_data,
                )
                for w in source_widgets
            ])

        return new_dashboard

    @staticmethod
    def delete_dashboard(dashboard):
        """1 DELETE — cascades to DashboardWidget automatically."""
        dashboard.delete()
