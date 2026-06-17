from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.text import slugify
from rest_framework.exceptions import ValidationError, PermissionDenied
from .models import Category, Article, ArticleComment


class CategoryService:
    @staticmethod
    def list(org):
        return Category.objects.filter(organization=org, is_active=True)

    @staticmethod
    def get(category_id, org):
        return get_object_or_404(Category, id=category_id, organization=org, is_active=True)

    @staticmethod
    def create(data, user, org):
        if not data.get('slug'):
            data['slug'] = slugify(data['name'])
        return Category.objects.create(**data, organization=org, created_by=user)

    @staticmethod
    def update(category, data, user):
        for field, value in data.items():
            setattr(category, field, value)
        category.save()
        return category


class ArticleService:
    @staticmethod
    def list(org, filters=None):
        qs = Article.objects.filter(organization=org, is_deleted=False).select_related('author', 'category')
        if filters:
            if filters.get('status'):
                qs = qs.filter(status=filters['status'])
            if filters.get('category'):
                qs = qs.filter(category_id=filters['category'])
            if filters.get('visibility'):
                qs = qs.filter(visibility=filters['visibility'])
            if filters.get('search'):
                qs = qs.filter(title__icontains=filters['search'])
        return qs.order_by('-updated_at')

    @staticmethod
    def get(article_id, org):
        return get_object_or_404(Article, id=article_id, organization=org, is_deleted=False)

    @staticmethod
    def get_by_slug(slug, org):
        return get_object_or_404(Article, slug=slug, organization=org, is_deleted=False)

    @staticmethod
    def create(data, user, org):
        if not data.get('slug'):
            data['slug'] = slugify(data['title'])
        # ensure slug uniqueness within the org
        base_slug = data['slug']
        counter = 1
        while Article.objects.filter(organization=org, slug=data['slug']).exists():
            data['slug'] = f'{base_slug}-{counter}'
            counter += 1
        return Article.objects.create(**data, organization=org, author=user, created_by=user, updated_by=user)

    @staticmethod
    def update(article, data, user):
        for field, value in data.items():
            setattr(article, field, value)
        article.updated_by = user
        article.version += 1
        article.save()
        return article

    @staticmethod
    def publish(article, user):
        if article.status == 'published':
            raise ValidationError('Article is already published.')
        article.status = 'published'
        article.published_at = timezone.now()
        article.updated_by = user
        article.save()
        return article

    @staticmethod
    def archive(article, user):
        article.status = 'archived'
        article.updated_by = user
        article.save()
        return article

    @staticmethod
    def delete(article, user):
        article.is_deleted = True
        article.updated_by = user
        article.save()

    @staticmethod
    def increment_views(article):
        Article.objects.filter(id=article.id).update(views=article.views + 1)

    @staticmethod
    def mark_helpful(article, helpful: bool):
        if helpful:
            Article.objects.filter(id=article.id).update(helpful_yes=article.helpful_yes + 1)
        else:
            Article.objects.filter(id=article.id).update(helpful_no=article.helpful_no + 1)


class CommentService:
    @staticmethod
    def list(article):
        return ArticleComment.objects.filter(article=article, is_deleted=False)

    @staticmethod
    def create(article, content, user):
        return ArticleComment.objects.create(article=article, content=content, author=user)

    @staticmethod
    def delete(comment_id, article, user):
        comment = get_object_or_404(ArticleComment, id=comment_id, article=article)
        if comment.author != user:
            raise PermissionDenied('You can only delete your own comments.')
        comment.is_deleted = True
        comment.save()
