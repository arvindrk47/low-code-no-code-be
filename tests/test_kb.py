from rest_framework.test import APITestCase
from rest_framework import status
from apps.kb.models import Category, Article
from .helpers import setup_user_org, authenticate


class KBArticleTests(APITestCase):
    def setUp(self):
        self.user, self.org = setup_user_org('kb@example.com', org_name='KB Org')
        authenticate(self.client, 'kb@example.com')
        self.category = Category.objects.create(organization=self.org, name='General', slug='general', created_by=self.user)

    def test_create_article(self):
        res = self.client.post('/api/v1/kb/articles/', {
            'title': 'How to Reset Password',
            'blocks': [{'type': 'paragraph', 'content': 'Follow these steps...'}],
            'category': str(self.category.id),
            'visibility': 'internal',
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data['title'], 'How to Reset Password')
        self.assertEqual(res.data['status'], 'draft')

    def test_list_articles(self):
        Article.objects.create(
            organization=self.org, category=self.category,
            title='Test Article', slug='test-article',
            blocks=[{'type': 'paragraph', 'content': 'Content'}],
            status='published', author=self.user
        )
        res = self.client.get('/api/v1/kb/articles/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        data = res.data if isinstance(res.data, list) else res.data.get('results', [])
        self.assertGreaterEqual(len(data), 1)

    def test_publish_article(self):
        article = Article.objects.create(
            organization=self.org, category=self.category,
            title='Draft Article', slug='draft-article',
            blocks=[], status='draft', author=self.user
        )
        res = self.client.post(f'/api/v1/kb/articles/{article.id}/publish/')
        self.assertIn(res.status_code, [status.HTTP_200_OK, status.HTTP_201_CREATED])
        article.refresh_from_db()
        self.assertEqual(article.status, 'published')

    def test_get_article_detail(self):
        article = Article.objects.create(
            organization=self.org, category=self.category,
            title='Detail Article', slug='detail-article',
            blocks=[{'type': 'heading', 'level': 2, 'content': 'Section'}],
            status='published', author=self.user
        )
        res = self.client.get(f'/api/v1/kb/articles/{article.id}/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['title'], 'Detail Article')

    def test_helpful_vote(self):
        article = Article.objects.create(
            organization=self.org, category=self.category,
            title='Helpful Article', slug='helpful-article',
            blocks=[], status='published', author=self.user
        )
        res = self.client.post(f'/api/v1/kb/articles/{article.id}/helpful/', {'helpful': True})
        self.assertIn(res.status_code, [status.HTTP_200_OK, status.HTTP_201_CREATED])

    def test_list_categories(self):
        res = self.client.get('/api/v1/kb/categories/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        data = res.data if isinstance(res.data, list) else res.data.get('results', [])
        self.assertGreaterEqual(len(data), 1)

    def test_filter_articles_by_status(self):
        res = self.client.get('/api/v1/kb/articles/?status=published')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
