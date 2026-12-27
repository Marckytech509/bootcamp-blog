from unittest.mock import patch

from django.contrib.auth.models import AnonymousUser, User
from django.test import RequestFactory, TestCase

from .models import Post
from .views import pageA, post_detail


class BlogPaginationTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.author = User.objects.create_user(username="reader")
        for i in range(6):
            Post.objects.create(title=str(i), slug="article-%s" % i,
                                content="Test", author=self.author)

    @patch("bcmp.views.render")
    def test_home_page_for_members_and_visitors(self, render):
        for user, template in [(self.author, "bcmp/acceuilU.html"),
                               (AnonymousUser(), "bcmp/acceuil.html")]:
            for value, page, size in [("1", 1, 5), ("bad", 1, 5), ("99", 2, 1)]:
                with self.subTest(template=template, value=value):
                    request = self.factory.get("/", {"page": value})
                    request.user = user
                    pageA(request)
                    _, actual, context = render.call_args[0]
                    self.assertEqual(actual, template)
                    self.assertEqual(context["posts"].number, page)
                    self.assertEqual(len(context["posts"]), size)

    @patch("bcmp.views.render")
    def test_invalid_comment_returns_bound_form_and_page(self, render):
        post = Post.objects.first()
        request = self.factory.post("/?page=2", {"email": "bad"})
        post_detail(request, post.created_on.year, post.created_on.month,
                    post.created_on.day, post.slug)
        context = render.call_args[0][2]
        self.assertEqual(context["posts"].number, 2)
        self.assertTrue(context["comment_form"].errors)
        self.assertFalse(post.comments.exists())
