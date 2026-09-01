from django.shortcuts import get_object_or_404
from django.utils.text import slugify
from rest_framework.exceptions import ValidationError
from .models import FormDefinition, FormSubmission


class FormDefinitionService:

    @staticmethod
    def list(org, filters=None):
        qs = FormDefinition.objects.filter(organization=org, is_deleted=False)
        if filters:
            if filters.get('status'):
                qs = qs.filter(status=filters['status'])
            if filters.get('search'):
                qs = qs.filter(name__icontains=filters['search'])
        return qs

    @staticmethod
    def create(org, user, data):
        name = data.get('name', 'Untitled Form')
        base_slug = slugify(name)
        slug = base_slug
        n = 1
        while FormDefinition.objects.filter(organization=org, slug=slug).exists():
            slug = f'{base_slug}-{n}'
            n += 1
        return FormDefinition.objects.create(
            organization=org,
            name=name,
            description=data.get('description', ''),
            slug=slug,
            fields=data.get('fields', []),
            settings=data.get('settings', {}),
            created_by=user,
            updated_by=user,
        )

    @staticmethod
    def get(org, pk):
        return get_object_or_404(FormDefinition, id=pk, organization=org, is_deleted=False)

    @staticmethod
    def get_by_slug(org, slug):
        return get_object_or_404(FormDefinition, slug=slug, organization=org, is_deleted=False, status='published')

    @staticmethod
    def update(org, user, pk, data):
        form = FormDefinitionService.get(org, pk)
        for field in ['name', 'description', 'fields', 'settings']:
            if field in data:
                setattr(form, field, data[field])
        form.version += 1
        form.updated_by = user
        form.save()
        return form

    @staticmethod
    def publish(org, user, pk):
        form = FormDefinitionService.get(org, pk)
        if form.status == 'archived':
            raise ValidationError('Cannot publish an archived form.')
        form.status = 'published'
        form.updated_by = user
        form.save()
        return form

    @staticmethod
    def delete(org, user, pk):
        form = FormDefinitionService.get(org, pk)
        form.is_deleted = True
        form.updated_by = user
        form.save()


class FormSubmissionService:

    @staticmethod
    def list(form_id, org, filters=None):
        qs = FormSubmission.objects.filter(form_id=form_id, organization=org)
        if filters:
            if filters.get('status'):
                qs = qs.filter(status=filters['status'])
        return qs

    @staticmethod
    def create(form, data, user=None, ip=None):
        return FormSubmission.objects.create(
            form=form,
            organization=form.organization,
            data=data,
            submitted_by=user,
            ip_address=ip,
        )

    @staticmethod
    def get(pk, org):
        return get_object_or_404(FormSubmission, id=pk, organization=org)
