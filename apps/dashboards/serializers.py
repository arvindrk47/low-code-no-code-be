from rest_framework import serializers
from .models import Dashboard, DashboardWidget


# ─── Widget ───────────────────────────────────────────────────────────────────

class DashboardWidgetSerializer(serializers.ModelSerializer):
    class Meta:
        model = DashboardWidget
        fields = ['id', 'widget_type', 'title', 'position', 'width', 'color', 'config', 'chart_data']


# ─── Dashboard list (no widgets — used for /dashboards/ index) ────────────────

class DashboardListSerializer(serializers.ModelSerializer):
    # Populated by annotate(widget_count=Count('widgets')) on the queryset.
    # Falls back to 0 for newly created dashboards where annotation is absent.
    widget_count = serializers.SerializerMethodField()
    owner_name = serializers.SerializerMethodField()

    class Meta:
        model = Dashboard
        fields = [
            'id', 'name', 'description', 'visibility', 'is_published',
            'widget_count', 'owner_name', 'created_at', 'updated_at',
        ]

    def get_widget_count(self, obj):
        # Use pre-annotated value when available (avoids extra query)
        if hasattr(obj, 'widget_count'):
            return obj.widget_count
        return 0

    def get_owner_name(self, obj):
        if obj.created_by:
            return obj.created_by.get_full_name() or obj.created_by.email
        return None


# ─── Dashboard detail (with widgets — used for builder load) ──────────────────

class DashboardDetailSerializer(serializers.ModelSerializer):
    # Populated by prefetch_related('widgets') on the queryset — no extra query.
    widgets = DashboardWidgetSerializer(many=True, read_only=True)
    owner_name = serializers.SerializerMethodField()

    class Meta:
        model = Dashboard
        fields = [
            'id', 'name', 'description', 'visibility', 'is_published',
            'layout_cols', 'widgets', 'owner_name', 'created_at', 'updated_at',
        ]

    def get_owner_name(self, obj):
        if obj.created_by:
            return obj.created_by.get_full_name() or obj.created_by.email
        return None


# ─── Input serializers ────────────────────────────────────────────────────────

class DashboardCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    description = serializers.CharField(required=False, default='', allow_blank=True)
    visibility = serializers.ChoiceField(
        choices=[Dashboard.VISIBILITY_PRIVATE, Dashboard.VISIBILITY_TEAM, Dashboard.VISIBILITY_PUBLIC],
        default=Dashboard.VISIBILITY_PRIVATE,
    )


class DashboardUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255, required=False)
    description = serializers.CharField(required=False, allow_blank=True)
    visibility = serializers.ChoiceField(
        choices=[Dashboard.VISIBILITY_PRIVATE, Dashboard.VISIBILITY_TEAM, Dashboard.VISIBILITY_PUBLIC],
        required=False,
    )


# ─── Bulk save (replaces all widgets atomically) ──────────────────────────────

class WidgetSaveSerializer(serializers.Serializer):
    widget_type = serializers.CharField(max_length=50)
    title = serializers.CharField(max_length=255)
    position = serializers.IntegerField(min_value=0)
    width = serializers.IntegerField(min_value=1, max_value=3)
    color = serializers.CharField(max_length=20, required=False, default='blue')
    config = serializers.JSONField(required=False, default=dict)
    chart_data = serializers.JSONField(required=False, allow_null=True, default=None)


class DashboardSaveSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255, required=False)
    widgets = WidgetSaveSerializer(many=True)
