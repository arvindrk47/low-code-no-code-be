from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from apps.users.models import Organization, OrganizationMember
from .services import CategoryService, ArticleService, CommentService
from .serializers import CategorySerializer, ArticleListSerializer, ArticleDetailSerializer, ArticleCommentSerializer


def _get_org(request):
    org_id = request.query_params.get('org') or request.data.get('organization')
    if not org_id:
        member = OrganizationMember.objects.filter(user=request.user, is_active=True).select_related('organization').first()
        if not member:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('No active organization found.')
        return member.organization
    return get_object_or_404(Organization, id=org_id, is_active=True)


# ─── Categories ───────────────────────────────────────────────────────────────

class CategoryListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        categories = CategoryService.list(org)
        return Response(CategorySerializer(categories, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = CategorySerializer(data=request.data)
        if s.is_valid():
            category = CategoryService.create(s.validated_data, request.user, org)
            return Response(CategorySerializer(category).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class CategoryDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, category_id):
        org = _get_org(request)
        category = CategoryService.get(category_id, org)
        return Response(CategorySerializer(category).data)

    def patch(self, request, category_id):
        org = _get_org(request)
        category = CategoryService.get(category_id, org)
        s = CategorySerializer(category, data=request.data, partial=True)
        if s.is_valid():
            category = CategoryService.update(category, s.validated_data, request.user)
            return Response(CategorySerializer(category).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


# ─── Articles ─────────────────────────────────────────────────────────────────

class ArticleListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        org = _get_org(request)
        filters = {k: v for k, v in request.query_params.items() if k in ('status', 'category', 'visibility', 'search')}
        articles = ArticleService.list(org, filters)
        return Response(ArticleListSerializer(articles, many=True).data)

    def post(self, request):
        org = _get_org(request)
        s = ArticleDetailSerializer(data=request.data)
        if s.is_valid():
            article = ArticleService.create(s.validated_data, request.user, org)
            return Response(ArticleDetailSerializer(article).data, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)


class ArticleDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, article_id):
        org = _get_org(request)
        article = ArticleService.get(article_id, org)
        ArticleService.increment_views(article)
        return Response(ArticleDetailSerializer(article).data)

    def patch(self, request, article_id):
        org = _get_org(request)
        article = ArticleService.get(article_id, org)
        s = ArticleDetailSerializer(article, data=request.data, partial=True)
        if s.is_valid():
            article = ArticleService.update(article, s.validated_data, request.user)
            return Response(ArticleDetailSerializer(article).data)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, article_id):
        org = _get_org(request)
        article = ArticleService.get(article_id, org)
        ArticleService.delete(article, request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ArticlePublishView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, article_id):
        org = _get_org(request)
        article = ArticleService.get(article_id, org)
        article = ArticleService.publish(article, request.user)
        return Response(ArticleDetailSerializer(article).data)


class ArticleHelpfulView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, article_id):
        org = _get_org(request)
        article = ArticleService.get(article_id, org)
        helpful = request.data.get('helpful', True)
        ArticleService.mark_helpful(article, helpful)
        return Response({'detail': 'Feedback recorded.'})


# ─── Comments ─────────────────────────────────────────────────────────────────

class ArticleCommentListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, article_id):
        org = _get_org(request)
        article = ArticleService.get(article_id, org)
        comments = CommentService.list(article)
        return Response(ArticleCommentSerializer(comments, many=True).data)

    def post(self, request, article_id):
        org = _get_org(request)
        article = ArticleService.get(article_id, org)
        content = request.data.get('content', '').strip()
        if not content:
            return Response({'detail': 'Content is required.'}, status=status.HTTP_400_BAD_REQUEST)
        comment = CommentService.create(article, content, request.user)
        return Response(ArticleCommentSerializer(comment).data, status=status.HTTP_201_CREATED)


class ArticleCommentDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, article_id, comment_id):
        org = _get_org(request)
        article = ArticleService.get(article_id, org)
        CommentService.delete(comment_id, article, request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)
