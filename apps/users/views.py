from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db import models
from .serializers import (
    UserSerializer, UserUpdateSerializer,
    RegisterSerializer, LoginSerializer, LogoutSerializer,
    PasswordResetRequestSerializer, PasswordResetConfirmSerializer, PasswordChangeSerializer,
    OrganizationSerializer, OrganizationCreateSerializer, OrganizationUpdateSerializer,
    OrganizationMemberSerializer, MemberInviteSerializer, MemberRoleUpdateSerializer,
    TeamSerializer, TeamCreateSerializer, TeamUpdateSerializer,
    TeamMembershipSerializer, TeamMemberAddSerializer, TeamMemberRoleUpdateSerializer,
    PermissionSerializer, RoleSerializer, RoleCreateSerializer, RoleUpdateSerializer,
    RolePermissionAssignSerializer, UserRoleSerializer, UserRoleAssignSerializer,
)
from .services import AuthService, UserService, OrganizationService, TeamService, RBACService


# ─── Auth Views ───────────────────────────────────────────────────────────────

class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = AuthService.register(serializer.validated_data)
            tokens = AuthService.get_tokens(user)
            return Response({'user': UserSerializer(user).data, 'tokens': tokens}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            tokens = AuthService.get_tokens(user)
            return Response({'user': UserSerializer(user).data, 'tokens': tokens})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        if serializer.is_valid():
            AuthService.logout(serializer.validated_data['refresh'])
            return Response({'detail': 'Logged out successfully.'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        if serializer.is_valid():
            token = AuthService.request_password_reset(serializer.validated_data['email'])
            response_data = {'detail': 'If the email exists, a reset token has been generated.'}
            if token:
                response_data['token'] = str(token.token)
                response_data['expires_at'] = token.expires_at
            return Response(response_data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        if serializer.is_valid():
            AuthService.confirm_password_reset(
                serializer.validated_data['token'],
                serializer.validated_data['password'],
            )
            return Response({'detail': 'Password reset successfully.'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PasswordChangeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = PasswordChangeSerializer(data=request.data)
        if serializer.is_valid():
            AuthService.change_password(
                request.user,
                serializer.validated_data['old_password'],
                serializer.validated_data['new_password'],
            )
            return Response({'detail': 'Password changed successfully.'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── User Views ───────────────────────────────────────────────────────────────

class UserListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        users = UserService.list_users()
        return Response(UserSerializer(users, many=True).data)


class UserSearchView(APIView):
    """Search users by email/name. Optionally exclude users already in an org."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        q = request.query_params.get('q', '').strip()
        exclude_org = request.query_params.get('exclude_org')
        if not q or len(q) < 2:
            return Response([])
        from .models import User as UserModel, OrganizationMember
        qs = UserModel.objects.filter(is_active=True).filter(
            models.Q(email__icontains=q) |
            models.Q(first_name__icontains=q) |
            models.Q(last_name__icontains=q)
        )
        if exclude_org:
            already_in = OrganizationMember.objects.filter(
                organization_id=exclude_org, is_active=True
            ).values_list('user_id', flat=True)
            qs = qs.exclude(id__in=already_in)
        return Response(UserSerializer(qs[:20], many=True).data)


class UserMeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def put(self, request):
        serializer = UserUpdateSerializer(request.user, data=request.data)
        if serializer.is_valid():
            user = UserService.update_user(request.user, serializer.validated_data, request.user)
            return Response(UserSerializer(user).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, user_id):
        user = UserService.get_user(user_id)
        return Response(UserSerializer(user).data)

    def put(self, request, user_id):
        user = UserService.get_user(user_id)
        serializer = UserUpdateSerializer(user, data=request.data)
        if serializer.is_valid():
            user = UserService.update_user(user, serializer.validated_data, request.user)
            return Response(UserSerializer(user).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, user_id):
        user = UserService.get_user(user_id)
        serializer = UserUpdateSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            user = UserService.update_user(user, serializer.validated_data, request.user)
            return Response(UserSerializer(user).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserDeactivateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, user_id):
        user = UserService.get_user(user_id)
        UserService.deactivate_user(user)
        return Response({'detail': 'User deactivated.'})


class UserActivateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, user_id):
        user = UserService.get_user(user_id)
        UserService.activate_user(user)
        return Response({'detail': 'User activated.'})


# ─── Organization Views ───────────────────────────────────────────────────────

class OrganizationListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        orgs = OrganizationService.list_user_organizations(request.user)
        return Response(OrganizationSerializer(orgs, many=True).data)

    def post(self, request):
        serializer = OrganizationCreateSerializer(data=request.data)
        if serializer.is_valid():
            org = OrganizationService.create_organization(serializer.validated_data, request.user)
            return Response(OrganizationSerializer(org).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class OrganizationDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, org_id):
        org = OrganizationService.get_organization(org_id)
        return Response(OrganizationSerializer(org).data)

    def put(self, request, org_id):
        org = OrganizationService.get_organization(org_id)
        serializer = OrganizationUpdateSerializer(org, data=request.data)
        if serializer.is_valid():
            org = OrganizationService.update_organization(org, serializer.validated_data, request.user)
            return Response(OrganizationSerializer(org).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, org_id):
        org = OrganizationService.get_organization(org_id)
        OrganizationService.delete_organization(org)
        return Response(status=status.HTTP_204_NO_CONTENT)


class OrganizationMemberListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, org_id):
        org = OrganizationService.get_organization(org_id)
        members = OrganizationService.list_members(org)
        return Response(OrganizationMemberSerializer(members, many=True).data)


class OrganizationMemberInviteView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, org_id):
        org = OrganizationService.get_organization(org_id)
        serializer = MemberInviteSerializer(data=request.data)
        if serializer.is_valid():
            member = OrganizationService.invite_member(org, serializer.validated_data)
            return Response(OrganizationMemberSerializer(member).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class OrganizationMemberDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, org_id, user_id):
        org = OrganizationService.get_organization(org_id)
        serializer = MemberRoleUpdateSerializer(data=request.data)
        if serializer.is_valid():
            member = OrganizationService.update_member_role(org, user_id, serializer.validated_data['role'])
            return Response(OrganizationMemberSerializer(member).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, org_id, user_id):
        org = OrganizationService.get_organization(org_id)
        OrganizationService.remove_member(org, user_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Team Views ───────────────────────────────────────────────────────────────

class TeamListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org_id = request.query_params.get('org')
        teams = TeamService.list_teams(org_id)
        return Response(TeamSerializer(teams, many=True).data)

    def post(self, request):
        serializer = TeamCreateSerializer(data=request.data)
        if serializer.is_valid():
            team = TeamService.create_team(serializer.validated_data, request.user)
            return Response(TeamSerializer(team).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TeamDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, team_id):
        team = TeamService.get_team(team_id)
        return Response(TeamSerializer(team).data)

    def put(self, request, team_id):
        team = TeamService.get_team(team_id)
        serializer = TeamUpdateSerializer(team, data=request.data)
        if serializer.is_valid():
            team = TeamService.update_team(team, serializer.validated_data, request.user)
            return Response(TeamSerializer(team).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, team_id):
        team = TeamService.get_team(team_id)
        TeamService.delete_team(team)
        return Response(status=status.HTTP_204_NO_CONTENT)


class TeamMemberListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, team_id):
        team = TeamService.get_team(team_id)
        members = TeamService.list_members(team)
        return Response(TeamMembershipSerializer(members, many=True).data)

    def post(self, request, team_id):
        team = TeamService.get_team(team_id)
        serializer = TeamMemberAddSerializer(data=request.data)
        if serializer.is_valid():
            membership = TeamService.add_member(
                team,
                serializer.validated_data['user_id'],
                serializer.validated_data['role'],
            )
            return Response(TeamMembershipSerializer(membership).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TeamMemberDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, team_id, user_id):
        team = TeamService.get_team(team_id)
        serializer = TeamMemberRoleUpdateSerializer(data=request.data)
        if serializer.is_valid():
            membership = TeamService.update_member_role(team, user_id, serializer.validated_data['role'])
            return Response(TeamMembershipSerializer(membership).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, team_id, user_id):
        team = TeamService.get_team(team_id)
        TeamService.remove_member(team, user_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── RBAC Views ───────────────────────────────────────────────────────────────

class PermissionListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        permissions = RBACService.list_permissions()
        return Response(PermissionSerializer(permissions, many=True).data)


class RoleListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org_id = request.query_params.get('org')
        roles = RBACService.list_roles(org_id)
        return Response(RoleSerializer(roles, many=True).data)

    def post(self, request):
        serializer = RoleCreateSerializer(data=request.data)
        if serializer.is_valid():
            role = RBACService.create_role(serializer.validated_data, request.user)
            return Response(RoleSerializer(role).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RoleDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, role_id):
        role = RBACService.get_role(role_id)
        return Response(RoleSerializer(role).data)

    def put(self, request, role_id):
        role = RBACService.get_role(role_id)
        serializer = RoleUpdateSerializer(role, data=request.data)
        if serializer.is_valid():
            role = RBACService.update_role(role, serializer.validated_data, request.user)
            return Response(RoleSerializer(role).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, role_id):
        role = RBACService.get_role(role_id)
        RBACService.delete_role(role)
        return Response(status=status.HTTP_204_NO_CONTENT)


class RolePermissionView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, role_id):
        role = RBACService.get_role(role_id)
        return Response(PermissionSerializer(role.permissions.all(), many=True).data)

    def post(self, request, role_id):
        role = RBACService.get_role(role_id)
        serializer = RolePermissionAssignSerializer(data=request.data)
        if serializer.is_valid():
            role = RBACService.assign_permissions(role, serializer.validated_data['permission_ids'])
            return Response(RoleSerializer(role).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RolePermissionDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, role_id, permission_id):
        role = RBACService.get_role(role_id)
        RBACService.remove_permission(role, permission_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class UserRoleListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, user_id):
        user_roles = RBACService.list_user_roles(user_id)
        return Response(UserRoleSerializer(user_roles, many=True).data)

    def post(self, request, user_id):
        serializer = UserRoleAssignSerializer(data=request.data)
        if serializer.is_valid():
            user_role = RBACService.assign_role_to_user(
                user_id,
                serializer.validated_data['role_id'],
                serializer.validated_data['organization_id'],
            )
            return Response(UserRoleSerializer(user_role).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserRoleDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, user_id, role_id):
        RBACService.remove_role_from_user(user_id, role_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
