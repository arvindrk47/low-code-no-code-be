from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Organization, OrganizationMember, Team, TeamMembership, Permission, Role, UserRole


# ─── User Serializers ─────────────────────────────────────────────────────────

class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name', 'full_name',
            'avatar', 'phone', 'is_active', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_full_name(self, obj):
        return obj.get_full_name()


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'avatar', 'phone']


# ─── Auth Serializers ─────────────────────────────────────────────────────────

class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    password = serializers.CharField(min_length=8, write_only=True)

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError('A user with this email already exists.')
        return value


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(email=data['email'], password=data['password'])
        if not user:
            raise serializers.ValidationError('Invalid credentials.')
        if not user.is_active:
            raise serializers.ValidationError('Account is inactive.')
        data['user'] = user
        return data


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.UUIDField()
    password = serializers.CharField(min_length=8, write_only=True)


class PasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(min_length=8, write_only=True)


# ─── Organization Serializers ─────────────────────────────────────────────────

class OrganizationSerializer(serializers.ModelSerializer):
    member_count = serializers.SerializerMethodField()

    class Meta:
        model = Organization
        fields = [
            'id', 'name', 'slug', 'domain', 'logo', 'plan',
            'is_active', 'settings', 'member_count', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_member_count(self, obj):
        return obj.members.filter(is_active=True).count()


class OrganizationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ['name', 'slug', 'domain', 'logo', 'plan']


class OrganizationUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ['name', 'domain', 'logo', 'plan', 'settings']


class OrganizationMemberSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = OrganizationMember
        fields = ['id', 'user', 'role', 'is_active', 'joined_at']


class MemberInviteSerializer(serializers.Serializer):
    """
    Dual-mode invite:
      Mode A (existing user): provide user_id
      Mode B (new user):      provide email + first_name + last_name + password
    role is required in both modes.
    """
    mode = serializers.ChoiceField(choices=['existing', 'new'], default='existing')
    role = serializers.ChoiceField(choices=['owner', 'admin', 'member'], default='member')

    # Mode A
    user_id = serializers.UUIDField(required=False)

    # Mode B
    email      = serializers.EmailField(required=False)
    first_name = serializers.CharField(max_length=150, required=False)
    last_name  = serializers.CharField(max_length=150, required=False, default='')
    password   = serializers.CharField(write_only=True, min_length=8, required=False)

    def validate(self, data):
        if data.get('mode', 'existing') == 'existing':
            if not data.get('user_id'):
                raise serializers.ValidationError({'user_id': 'user_id is required for mode=existing.'})
        else:
            for field in ('email', 'first_name', 'password'):
                if not data.get(field):
                    raise serializers.ValidationError({field: f'{field} is required for mode=new.'})
        return data


class MemberRoleUpdateSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=['owner', 'admin', 'member'])


# ─── Team Serializers ─────────────────────────────────────────────────────────

class TeamSerializer(serializers.ModelSerializer):
    member_count = serializers.SerializerMethodField()

    class Meta:
        model = Team
        fields = [
            'id', 'organization', 'name', 'description',
            'is_active', 'member_count', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_member_count(self, obj):
        return obj.memberships.filter(is_active=True).count()


class TeamCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ['organization', 'name', 'description']


class TeamUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ['name', 'description']


class TeamMembershipSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = TeamMembership
        fields = ['id', 'user', 'role', 'is_active', 'joined_at']


class TeamMemberAddSerializer(serializers.Serializer):
    user_id = serializers.UUIDField()
    role = serializers.ChoiceField(choices=['lead', 'member'], default='member')


class TeamMemberRoleUpdateSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=['lead', 'member'])


# ─── RBAC Serializers ─────────────────────────────────────────────────────────

class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ['id', 'module', 'action', 'codename', 'name', 'description']


class RoleSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True, read_only=True)
    permission_count = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = [
            'id', 'organization', 'name', 'description', 'is_system',
            'is_active', 'permissions', 'permission_count', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'is_system', 'created_at', 'updated_at']

    def get_permission_count(self, obj):
        return obj.role_permissions.count()


class RoleCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ['organization', 'name', 'description']


class RoleUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ['name', 'description']


class RolePermissionAssignSerializer(serializers.Serializer):
    permission_ids = serializers.ListField(child=serializers.UUIDField())


class UserRoleSerializer(serializers.ModelSerializer):
    role = RoleSerializer(read_only=True)

    class Meta:
        model = UserRole
        fields = ['id', 'role', 'organization', 'is_active', 'created_at']


class UserRoleAssignSerializer(serializers.Serializer):
    role_id = serializers.UUIDField()
    organization_id = serializers.UUIDField()
