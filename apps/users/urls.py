from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    # Auth
    RegisterView, LoginView, LogoutView,
    PasswordResetRequestView, PasswordResetConfirmView, PasswordChangeView,
    # Users
    UserListView, UserMeView, UserDetailView, UserDeactivateView, UserActivateView, UserSearchView,
    # Organizations
    OrganizationListView, OrganizationDetailView,
    OrganizationMemberListView, OrganizationMemberInviteView, OrganizationMemberDetailView,
    # Teams
    TeamListView, TeamDetailView, TeamMemberListView, TeamMemberDetailView,
    # RBAC
    PermissionListView, RoleListView, RoleDetailView,
    RolePermissionView, RolePermissionDetailView,
    UserRoleListView, UserRoleDetailView,
)

urlpatterns = [
    # ── Auth ──────────────────────────────────────────────────────────────────
    path('auth/register/', RegisterView.as_view(), name='auth-register'),
    path('auth/login/', LoginView.as_view(), name='auth-login'),
    path('auth/logout/', LogoutView.as_view(), name='auth-logout'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='auth-token-refresh'),
    path('auth/password-reset/request/', PasswordResetRequestView.as_view(), name='auth-password-reset-request'),
    path('auth/password-reset/confirm/', PasswordResetConfirmView.as_view(), name='auth-password-reset-confirm'),
    path('auth/password-change/', PasswordChangeView.as_view(), name='auth-password-change'),

    # ── Users ─────────────────────────────────────────────────────────────────
    path('users/', UserListView.as_view(), name='user-list'),
    path('users/search/', UserSearchView.as_view(), name='user-search'),
    path('users/me/', UserMeView.as_view(), name='user-me'),
    path('users/<uuid:user_id>/', UserDetailView.as_view(), name='user-detail'),
    path('users/<uuid:user_id>/deactivate/', UserDeactivateView.as_view(), name='user-deactivate'),
    path('users/<uuid:user_id>/activate/', UserActivateView.as_view(), name='user-activate'),
    path('users/<uuid:user_id>/roles/', UserRoleListView.as_view(), name='user-roles'),
    path('users/<uuid:user_id>/roles/<uuid:role_id>/', UserRoleDetailView.as_view(), name='user-role-detail'),

    # ── Organizations ─────────────────────────────────────────────────────────
    path('organizations/', OrganizationListView.as_view(), name='org-list'),
    path('organizations/<uuid:org_id>/', OrganizationDetailView.as_view(), name='org-detail'),
    path('organizations/<uuid:org_id>/members/', OrganizationMemberListView.as_view(), name='org-member-list'),
    path('organizations/<uuid:org_id>/members/invite/', OrganizationMemberInviteView.as_view(), name='org-member-invite'),
    path('organizations/<uuid:org_id>/members/<uuid:user_id>/', OrganizationMemberDetailView.as_view(), name='org-member-detail'),

    # ── Teams ─────────────────────────────────────────────────────────────────
    path('teams/', TeamListView.as_view(), name='team-list'),
    path('teams/<uuid:team_id>/', TeamDetailView.as_view(), name='team-detail'),
    path('teams/<uuid:team_id>/members/', TeamMemberListView.as_view(), name='team-member-list'),
    path('teams/<uuid:team_id>/members/<uuid:user_id>/', TeamMemberDetailView.as_view(), name='team-member-detail'),

    # ── RBAC ──────────────────────────────────────────────────────────────────
    path('permissions/', PermissionListView.as_view(), name='permission-list'),
    path('roles/', RoleListView.as_view(), name='role-list'),
    path('roles/<uuid:role_id>/', RoleDetailView.as_view(), name='role-detail'),
    path('roles/<uuid:role_id>/permissions/', RolePermissionView.as_view(), name='role-permissions'),
    path('roles/<uuid:role_id>/permissions/<uuid:permission_id>/', RolePermissionDetailView.as_view(), name='role-permission-detail'),
]
