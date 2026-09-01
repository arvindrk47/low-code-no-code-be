from django.urls import path
from .views import (
    VendorListView, VendorDetailView,
    PurchaseRequisitionListView, PurchaseRequisitionDetailView,
    PRSubmitView, PRApproveView, PRRejectView,
    PurchaseOrderListView, PurchaseOrderDetailView,
    BudgetListView, BudgetDetailView,
)

urlpatterns = [
    # Vendors
    path('procurement/vendors/', VendorListView.as_view()),
    path('procurement/vendors/<uuid:pk>/', VendorDetailView.as_view()),

    # Purchase Requisitions
    path('procurement/requisitions/', PurchaseRequisitionListView.as_view()),
    path('procurement/requisitions/<uuid:pk>/', PurchaseRequisitionDetailView.as_view()),
    path('procurement/requisitions/<uuid:pk>/submit/', PRSubmitView.as_view()),
    path('procurement/requisitions/<uuid:pk>/approve/', PRApproveView.as_view()),
    path('procurement/requisitions/<uuid:pk>/reject/', PRRejectView.as_view()),

    # Purchase Orders
    path('procurement/purchase-orders/', PurchaseOrderListView.as_view()),
    path('procurement/purchase-orders/<uuid:pk>/', PurchaseOrderDetailView.as_view()),

    # Budgets
    path('procurement/budgets/', BudgetListView.as_view()),
    path('procurement/budgets/<uuid:pk>/', BudgetDetailView.as_view()),
]
