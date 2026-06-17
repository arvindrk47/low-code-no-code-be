from django.urls import path
from .views import (
    CategoryListView, CategoryDetailView,
    ArticleListView, ArticleDetailView, ArticlePublishView, ArticleHelpfulView,
    ArticleCommentListView, ArticleCommentDetailView,
)

urlpatterns = [
    path('kb/categories/',                                          CategoryListView.as_view(),         name='kb-category-list'),
    path('kb/categories/<uuid:category_id>/',                       CategoryDetailView.as_view(),       name='kb-category-detail'),

    path('kb/articles/',                                            ArticleListView.as_view(),          name='kb-article-list'),
    path('kb/articles/<uuid:article_id>/',                          ArticleDetailView.as_view(),        name='kb-article-detail'),
    path('kb/articles/<uuid:article_id>/publish/',                  ArticlePublishView.as_view(),       name='kb-article-publish'),
    path('kb/articles/<uuid:article_id>/helpful/',                  ArticleHelpfulView.as_view(),       name='kb-article-helpful'),
    path('kb/articles/<uuid:article_id>/comments/',                 ArticleCommentListView.as_view(),   name='kb-article-comment-list'),
    path('kb/articles/<uuid:article_id>/comments/<uuid:comment_id>/', ArticleCommentDetailView.as_view(), name='kb-article-comment-detail'),
]
