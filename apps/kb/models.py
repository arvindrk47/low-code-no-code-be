import uuid
from django.db import models
from apps.users.models import User, Organization


class Category(models.Model):
    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='kb_categories')
    name         = models.CharField(max_length=255)
    description  = models.TextField(blank=True)
    icon         = models.CharField(max_length=50, blank=True)
    color        = models.CharField(max_length=20, default='#3B82F6')
    slug         = models.SlugField(max_length=100)
    order        = models.IntegerField(default=0)
    is_active    = models.BooleanField(default=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)
    created_by   = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_kb_categories')

    class Meta:
        db_table = 'kb_category'
        unique_together = ('organization', 'slug')
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class Article(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'), ('review', 'Under Review'),
        ('published', 'Published'), ('archived', 'Archived'),
    ]
    VISIBILITY_CHOICES = [('internal', 'Internal'), ('public', 'Public')]

    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='kb_articles')
    category     = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='articles')
    author       = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='authored_articles')
    title        = models.CharField(max_length=500)
    slug         = models.SlugField(max_length=500)
    excerpt      = models.TextField(blank=True)
    blocks       = models.JSONField(default=list, blank=True)
    status       = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    visibility   = models.CharField(max_length=20, choices=VISIBILITY_CHOICES, default='internal')
    tags         = models.JSONField(default=list, blank=True)
    views        = models.IntegerField(default=0)
    helpful_yes  = models.IntegerField(default=0)
    helpful_no   = models.IntegerField(default=0)
    review_date  = models.DateField(null=True, blank=True)
    expiry_date  = models.DateField(null=True, blank=True)
    version      = models.IntegerField(default=1)
    is_deleted   = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)
    created_by   = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_articles')
    updated_by   = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_articles')

    class Meta:
        db_table = 'kb_article'
        unique_together = ('organization', 'slug')
        ordering = ['-updated_at']

    def __str__(self):
        return self.title


class ArticleComment(models.Model):
    id         = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    article    = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='comments')
    author     = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='kb_comments')
    content    = models.TextField()
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'kb_article_comment'
        ordering = ['created_at']

    def __str__(self):
        return f'Comment on {self.article.title}'
