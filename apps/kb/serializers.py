from rest_framework import serializers
from .models import Category, Article, ArticleComment


class CategorySerializer(serializers.ModelSerializer):
    article_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'icon', 'color', 'slug', 'order', 'is_active', 'article_count', 'created_at']
        read_only_fields = ['id', 'created_at']

    def get_article_count(self, obj):
        return obj.articles.filter(is_deleted=False, status='published').count()


class ArticleListSerializer(serializers.ModelSerializer):
    author_name   = serializers.CharField(source='author.get_full_name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Article
        fields = [
            'id', 'title', 'slug', 'excerpt', 'status', 'visibility', 'tags',
            'views', 'helpful_yes', 'helpful_no', 'version', 'author', 'author_name',
            'category', 'category_name', 'published_at', 'review_date', 'expiry_date',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'views', 'helpful_yes', 'helpful_no', 'created_at', 'updated_at']


class ArticleDetailSerializer(serializers.ModelSerializer):
    author_name   = serializers.CharField(source='author.get_full_name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Article
        fields = [
            'id', 'title', 'slug', 'excerpt', 'blocks', 'status', 'visibility', 'tags',
            'views', 'helpful_yes', 'helpful_no', 'version', 'author', 'author_name',
            'category', 'category_name', 'published_at', 'review_date', 'expiry_date',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'slug', 'views', 'helpful_yes', 'helpful_no', 'published_at', 'created_at', 'updated_at']


class ArticleCommentSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)

    class Meta:
        model = ArticleComment
        fields = ['id', 'content', 'author', 'author_name', 'created_at']
        read_only_fields = ['id', 'author', 'created_at']
