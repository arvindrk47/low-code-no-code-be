from django.urls import path
from .views import (
    CategoryListView, CategoryDetailView,
    SLAPolicyListView, SLAPolicyDetailView,
    TicketListView, TicketDetailView, MyTicketsView, MyQueueView,
    TicketCommentListView, TicketCommentDetailView,
    TicketAttachmentListView,
    ProblemListView, ProblemDetailView,
    ChangeListView, ChangeDetailView, ChangeApprovalListView, ChangeApprovalDecideView,
    ReleaseListView, ReleaseDetailView,
    ServiceCatalogListView, ServiceCatalogDetailView,
    ServiceRequestListView, ServiceRequestDetailView,
    AssetListView, AssetDetailView,
    AssignmentRuleListView, AssignmentRuleDetailView,
)

urlpatterns = [
    # ── Categories ────────────────────────────────────────────────────────────
    path('itsm/categories/',                    CategoryListView.as_view(),   name='itsm-category-list'),
    path('itsm/categories/<uuid:category_id>/', CategoryDetailView.as_view(), name='itsm-category-detail'),

    # ── SLA Policies ──────────────────────────────────────────────────────────
    path('itsm/sla-policies/',                  SLAPolicyListView.as_view(),   name='itsm-sla-policy-list'),
    path('itsm/sla-policies/<uuid:policy_id>/', SLAPolicyDetailView.as_view(), name='itsm-sla-policy-detail'),

    # ── Tickets ───────────────────────────────────────────────────────────────
    path('itsm/tickets/',                                                  TicketListView.as_view(),           name='itsm-ticket-list'),
    path('itsm/tickets/my/',                                               MyTicketsView.as_view(),            name='itsm-ticket-my'),
    path('itsm/tickets/queue/',                                            MyQueueView.as_view(),              name='itsm-ticket-queue'),
    path('itsm/tickets/<uuid:ticket_id>/',                                 TicketDetailView.as_view(),         name='itsm-ticket-detail'),
    path('itsm/tickets/<uuid:ticket_id>/comments/',                        TicketCommentListView.as_view(),    name='itsm-ticket-comment-list'),
    path('itsm/tickets/<uuid:ticket_id>/comments/<uuid:comment_id>/',      TicketCommentDetailView.as_view(),  name='itsm-ticket-comment-detail'),
    path('itsm/tickets/<uuid:ticket_id>/attachments/',                     TicketAttachmentListView.as_view(), name='itsm-ticket-attachment-list'),

    # ── Problems ──────────────────────────────────────────────────────────────
    path('itsm/problems/',                    ProblemListView.as_view(),   name='itsm-problem-list'),
    path('itsm/problems/<uuid:problem_id>/',  ProblemDetailView.as_view(), name='itsm-problem-detail'),

    # ── Changes ───────────────────────────────────────────────────────────────
    path('itsm/changes/',                                                     ChangeListView.as_view(),           name='itsm-change-list'),
    path('itsm/changes/<uuid:change_id>/',                                    ChangeDetailView.as_view(),         name='itsm-change-detail'),
    path('itsm/changes/<uuid:change_id>/approvals/',                          ChangeApprovalListView.as_view(),   name='itsm-change-approval-list'),
    path('itsm/changes/<uuid:change_id>/approvals/<uuid:approval_id>/decide/', ChangeApprovalDecideView.as_view(), name='itsm-change-approval-decide'),

    # ── Releases ──────────────────────────────────────────────────────────────
    path('itsm/releases/',                    ReleaseListView.as_view(),   name='itsm-release-list'),
    path('itsm/releases/<uuid:release_id>/',  ReleaseDetailView.as_view(), name='itsm-release-detail'),

    # ── Service Catalog ───────────────────────────────────────────────────────
    path('itsm/catalog/',                   ServiceCatalogListView.as_view(),   name='itsm-catalog-list'),
    path('itsm/catalog/<uuid:item_id>/',    ServiceCatalogDetailView.as_view(), name='itsm-catalog-detail'),

    # ── Service Requests ──────────────────────────────────────────────────────
    path('itsm/requests/',                        ServiceRequestListView.as_view(),   name='itsm-request-list'),
    path('itsm/requests/<uuid:request_id>/',       ServiceRequestDetailView.as_view(), name='itsm-request-detail'),

    # ── Assets ────────────────────────────────────────────────────────────────
    path('itsm/assets/',                  AssetListView.as_view(),   name='itsm-asset-list'),
    path('itsm/assets/<uuid:asset_id>/',  AssetDetailView.as_view(), name='itsm-asset-detail'),

    # ── Assignment Rules ──────────────────────────────────────────────────────
    path('itsm/assignment-rules/',                  AssignmentRuleListView.as_view(),   name='itsm-assignment-rule-list'),
    path('itsm/assignment-rules/<uuid:rule_id>/',   AssignmentRuleDetailView.as_view(), name='itsm-assignment-rule-detail'),
]
