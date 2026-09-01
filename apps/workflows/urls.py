from django.urls import path
from .views import (
    WorkflowDefinitionListCreateView,
    WorkflowDefinitionDetailView,
    WorkflowDefinitionActivateView,
    WorkflowDefinitionDeactivateView,
    WorkflowDefinitionCloneView,
    WorkflowInstanceListView,
    WorkflowInstanceDetailView,
    WorkflowInstanceDecideView,
)

urlpatterns = [
    path('workflows/', WorkflowDefinitionListCreateView.as_view(), name='workflow-list-create'),
    path('workflows/<uuid:workflow_id>/', WorkflowDefinitionDetailView.as_view(), name='workflow-detail'),
    path('workflows/<uuid:workflow_id>/activate/', WorkflowDefinitionActivateView.as_view(), name='workflow-activate'),
    path('workflows/<uuid:workflow_id>/deactivate/', WorkflowDefinitionDeactivateView.as_view(), name='workflow-deactivate'),
    path('workflows/<uuid:workflow_id>/clone/', WorkflowDefinitionCloneView.as_view(), name='workflow-clone'),
    path('workflow-instances/', WorkflowInstanceListView.as_view(), name='workflow-instance-list'),
    path('workflow-instances/<uuid:instance_id>/', WorkflowInstanceDetailView.as_view(), name='workflow-instance-detail'),
    path('workflow-instances/<uuid:instance_id>/decide/', WorkflowInstanceDecideView.as_view(), name='workflow-instance-decide'),
]
