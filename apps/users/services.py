import uuid
from django.utils import timezone
from datetime import timedelta
from django.shortcuts import get_object_or_404
from django.utils.text import slugify
from rest_framework.exceptions import ValidationError, AuthenticationFailed, PermissionDenied
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from .models import (
    User, PasswordResetToken, Organization, OrganizationMember,
    Team, TeamMembership, Permission, Role, RolePermission, UserRole,
)


# ─── Auth Service ─────────────────────────────────────────────────────────────

class AuthService:
    @staticmethod
    def register(data):
        return User.objects.create_user(
            email=data['email'],
            password=data['password'],
            first_name=data['first_name'],
            last_name=data['last_name'],
        )

    @staticmethod
    def get_tokens(user):
        refresh = RefreshToken.for_user(user)
        return {
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }

    @staticmethod
    def logout(refresh_token):
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except TokenError:
            raise ValidationError('Invalid or expired token.')

    @staticmethod
    def request_password_reset(email):
        try:
            user = User.objects.get(email=email, is_active=True)
        except User.DoesNotExist:
            return None
        token = PasswordResetToken.objects.create(
            user=user,
            token=uuid.uuid4(),
            expires_at=timezone.now() + timedelta(hours=1),
        )
        return token

    @staticmethod
    def confirm_password_reset(token_value, new_password):
        try:
            token = PasswordResetToken.objects.get(token=token_value, is_used=False)
        except PasswordResetToken.DoesNotExist:
            raise ValidationError('Invalid or expired reset token.')
        if timezone.now() > token.expires_at:
            raise ValidationError('Reset token has expired.')
        token.user.set_password(new_password)
        token.user.save()
        token.is_used = True
        token.save()
        return token.user

    @staticmethod
    def change_password(user, old_password, new_password):
        if not user.check_password(old_password):
            raise AuthenticationFailed('Current password is incorrect.')
        user.set_password(new_password)
        user.save()


# ─── User Service ─────────────────────────────────────────────────────────────

class UserService:
    @staticmethod
    def list_users():
        return User.objects.filter(is_active=True).order_by('first_name')

    @staticmethod
    def get_user(user_id):
        return get_object_or_404(User, id=user_id)

    @staticmethod
    def update_user(user, data, updated_by=None):
        for field, value in data.items():
            setattr(user, field, value)
        if updated_by:
            user.updated_by = updated_by
        user.save()
        return user

    @staticmethod
    def deactivate_user(user):
        user.is_active = False
        user.save()

    @staticmethod
    def activate_user(user):
        user.is_active = True
        user.save()


# ─── Organization Service ─────────────────────────────────────────────────────

class OrganizationService:
    @staticmethod
    def list_user_organizations(user):
        return Organization.objects.filter(
            members__user=user, members__is_active=True, is_active=True
        ).distinct()

    @staticmethod
    def get_organization(org_id):
        return get_object_or_404(Organization, id=org_id, is_active=True)

    @staticmethod
    def create_organization(data, user):
        if not data.get('slug'):
            data['slug'] = slugify(data['name'])
        org = Organization.objects.create(**data, created_by=user, updated_by=user)
        OrganizationMember.objects.create(organization=org, user=user, role='owner')
        return org

    @staticmethod
    def update_organization(org, data, user):
        for field, value in data.items():
            setattr(org, field, value)
        org.updated_by = user
        org.save()
        return org

    @staticmethod
    def delete_organization(org):
        org.is_active = False
        org.save()

    @staticmethod
    def list_members(org):
        return OrganizationMember.objects.filter(
            organization=org, is_active=True
        ).select_related('user')

    @staticmethod
    def invite_member(org, validated_data):
        mode = validated_data.get('mode', 'existing')
        role = validated_data['role']

        if mode == 'existing':
            user = get_object_or_404(User, id=validated_data['user_id'], is_active=True)
        else:
            email = validated_data['email'].lower()
            if User.objects.filter(email=email).exists():
                raise ValidationError(f'A user with email {email} already exists. Use mode=existing.')
            user = User.objects.create_user(
                email=email,
                first_name=validated_data['first_name'],
                last_name=validated_data.get('last_name', ''),
                password=validated_data['password'],
            )

        existing = OrganizationMember.objects.filter(organization=org, user=user).first()
        if existing:
            if existing.is_active:
                raise ValidationError('User is already a member of this organization.')
            existing.is_active = True
            existing.role = role
            existing.save()
            return existing

        return OrganizationMember.objects.create(organization=org, user=user, role=role)

    @staticmethod
    def update_member_role(org, user_id, role):
        member = get_object_or_404(OrganizationMember, organization=org, user_id=user_id, is_active=True)
        member.role = role
        member.save()
        return member

    @staticmethod
    def remove_member(org, user_id):
        member = get_object_or_404(OrganizationMember, organization=org, user_id=user_id, is_active=True)
        member.is_active = False
        member.save()


# ─── Team Service ─────────────────────────────────────────────────────────────

class TeamService:
    @staticmethod
    def list_teams(org_id):
        return Team.objects.filter(organization_id=org_id, is_active=True)

    @staticmethod
    def get_team(team_id):
        return get_object_or_404(Team, id=team_id, is_active=True)

    @staticmethod
    def create_team(data, user):
        return Team.objects.create(**data, created_by=user, updated_by=user)

    @staticmethod
    def update_team(team, data, user):
        for field, value in data.items():
            setattr(team, field, value)
        team.updated_by = user
        team.save()
        return team

    @staticmethod
    def delete_team(team):
        team.is_active = False
        team.save()

    @staticmethod
    def list_members(team):
        return TeamMembership.objects.filter(team=team, is_active=True).select_related('user')

    @staticmethod
    def add_member(team, user_id, role):
        user = get_object_or_404(User, id=user_id, is_active=True)
        if TeamMembership.objects.filter(team=team, user=user, is_active=True).exists():
            raise ValidationError('User is already a member of this team.')
        return TeamMembership.objects.create(team=team, user=user, role=role)

    @staticmethod
    def update_member_role(team, user_id, role):
        membership = get_object_or_404(TeamMembership, team=team, user_id=user_id, is_active=True)
        membership.role = role
        membership.save()
        return membership

    @staticmethod
    def remove_member(team, user_id):
        membership = get_object_or_404(TeamMembership, team=team, user_id=user_id, is_active=True)
        membership.is_active = False
        membership.save()


# ─── RBAC Service ─────────────────────────────────────────────────────────────

class RBACService:
    @staticmethod
    def list_permissions():
        return Permission.objects.all().order_by('module', 'action')

    @staticmethod
    def list_roles(org_id=None):
        system_roles = Role.objects.filter(is_active=True, is_system=True)
        if org_id:
            org_roles = Role.objects.filter(is_active=True, organization_id=org_id)
            return (system_roles | org_roles).distinct()
        return system_roles

    @staticmethod
    def get_role(role_id):
        return get_object_or_404(Role, id=role_id, is_active=True)

    @staticmethod
    def create_role(data, user):
        return Role.objects.create(**data, created_by=user, updated_by=user)

    @staticmethod
    def update_role(role, data, user):
        if role.is_system:
            raise PermissionDenied('System roles cannot be modified.')
        for field, value in data.items():
            setattr(role, field, value)
        role.updated_by = user
        role.save()
        return role

    @staticmethod
    def delete_role(role):
        if role.is_system:
            raise PermissionDenied('System roles cannot be deleted.')
        role.is_active = False
        role.save()

    @staticmethod
    def assign_permissions(role, permission_ids):
        permissions = Permission.objects.filter(id__in=permission_ids)
        for perm in permissions:
            RolePermission.objects.get_or_create(role=role, permission=perm)
        return role

    @staticmethod
    def remove_permission(role, permission_id):
        get_object_or_404(RolePermission, role=role, permission_id=permission_id).delete()

    @staticmethod
    def list_user_roles(user_id):
        return UserRole.objects.filter(user_id=user_id, is_active=True).select_related('role', 'organization')

    @staticmethod
    def assign_role_to_user(user_id, role_id, org_id):
        user = get_object_or_404(User, id=user_id)
        role = get_object_or_404(Role, id=role_id)
        org = get_object_or_404(Organization, id=org_id)
        if UserRole.objects.filter(user=user, role=role, organization=org, is_active=True).exists():
            raise ValidationError('User already has this role in this organization.')
        return UserRole.objects.create(user=user, role=role, organization=org)

    @staticmethod
    def remove_role_from_user(user_id, role_id):
        user_role = get_object_or_404(UserRole, user_id=user_id, role_id=role_id, is_active=True)
        user_role.is_active = False
        user_role.save()
