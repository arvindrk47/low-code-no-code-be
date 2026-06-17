from django.urls import path
from .views import (
    CRMDashboardView,
    AccountListView, AccountDetailView,
    ContactListView, ContactDetailView,
    LeadListView, LeadDetailView, LeadConvertView,
    DealListView, DealDetailView, DealMoveStageView,
    PipelineListView, PipelineStagesView,
    ActivityListView, ActivityDetailView,
    ProductListView, ProductDetailView,
    QuoteListView, QuoteDetailView, QuoteLineItemView,
)

urlpatterns = [
    # Dashboard
    path('crm/dashboard/',                                  CRMDashboardView.as_view(),       name='crm-dashboard'),

    # Accounts
    path('crm/accounts/',                                   AccountListView.as_view(),         name='crm-account-list'),
    path('crm/accounts/<uuid:account_id>/',                 AccountDetailView.as_view(),       name='crm-account-detail'),

    # Contacts
    path('crm/contacts/',                                   ContactListView.as_view(),         name='crm-contact-list'),
    path('crm/contacts/<uuid:contact_id>/',                 ContactDetailView.as_view(),       name='crm-contact-detail'),

    # Leads
    path('crm/leads/',                                      LeadListView.as_view(),            name='crm-lead-list'),
    path('crm/leads/<uuid:lead_id>/',                       LeadDetailView.as_view(),          name='crm-lead-detail'),
    path('crm/leads/<uuid:lead_id>/convert/',               LeadConvertView.as_view(),         name='crm-lead-convert'),

    # Deals
    path('crm/deals/',                                      DealListView.as_view(),            name='crm-deal-list'),
    path('crm/deals/<uuid:deal_id>/',                       DealDetailView.as_view(),          name='crm-deal-detail'),
    path('crm/deals/<uuid:deal_id>/move-stage/',            DealMoveStageView.as_view(),       name='crm-deal-move-stage'),

    # Pipelines
    path('crm/pipelines/',                                  PipelineListView.as_view(),        name='crm-pipeline-list'),
    path('crm/pipelines/<uuid:pipeline_id>/stages/',        PipelineStagesView.as_view(),      name='crm-pipeline-stages'),

    # Activities
    path('crm/activities/',                                 ActivityListView.as_view(),        name='crm-activity-list'),
    path('crm/activities/<uuid:activity_id>/',              ActivityDetailView.as_view(),      name='crm-activity-detail'),

    # Products
    path('crm/products/',                                   ProductListView.as_view(),         name='crm-product-list'),
    path('crm/products/<uuid:product_id>/',                 ProductDetailView.as_view(),       name='crm-product-detail'),

    # Quotes
    path('crm/quotes/',                                     QuoteListView.as_view(),           name='crm-quote-list'),
    path('crm/quotes/<uuid:quote_id>/',                     QuoteDetailView.as_view(),         name='crm-quote-detail'),
    path('crm/quotes/<uuid:quote_id>/line-items/',          QuoteLineItemView.as_view(),       name='crm-quote-line-items'),
    path('crm/quotes/<uuid:quote_id>/line-items/<uuid:line_item_id>/', QuoteLineItemView.as_view(), name='crm-quote-line-item-detail'),
]
