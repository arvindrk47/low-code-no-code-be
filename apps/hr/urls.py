from django.urls import path
from .views import (
    LeaveTypeListView,
    LeaveRequestListView, MyLeaveRequestsView, LeaveRequestDetailView,
    LeaveApproveView, LeaveRejectView, LeaveCancelView,
    ExpenseClaimListView, MyExpenseClaimsView, ExpenseClaimDetailView,
    ExpenseSubmitView, ExpenseApproveView, ExpenseRejectView,
    HRCaseListView, HRCaseDetailView, HRCaseResolveView, HRCaseCloseView,
)

urlpatterns = [
    # Leave Types
    path('hr/leave-types/', LeaveTypeListView.as_view()),

    # Leave Requests
    path('hr/leaves/', LeaveRequestListView.as_view()),
    path('hr/leaves/my/', MyLeaveRequestsView.as_view()),
    path('hr/leaves/<uuid:pk>/', LeaveRequestDetailView.as_view()),
    path('hr/leaves/<uuid:pk>/approve/', LeaveApproveView.as_view()),
    path('hr/leaves/<uuid:pk>/reject/', LeaveRejectView.as_view()),
    path('hr/leaves/<uuid:pk>/cancel/', LeaveCancelView.as_view()),

    # Expense Claims
    path('hr/expenses/', ExpenseClaimListView.as_view()),
    path('hr/expenses/my/', MyExpenseClaimsView.as_view()),
    path('hr/expenses/<uuid:pk>/', ExpenseClaimDetailView.as_view()),
    path('hr/expenses/<uuid:pk>/submit/', ExpenseSubmitView.as_view()),
    path('hr/expenses/<uuid:pk>/approve/', ExpenseApproveView.as_view()),
    path('hr/expenses/<uuid:pk>/reject/', ExpenseRejectView.as_view()),

    # HR Cases
    path('hr/cases/', HRCaseListView.as_view()),
    path('hr/cases/<uuid:pk>/', HRCaseDetailView.as_view()),
    path('hr/cases/<uuid:pk>/resolve/', HRCaseResolveView.as_view()),
    path('hr/cases/<uuid:pk>/close/', HRCaseCloseView.as_view()),
]
