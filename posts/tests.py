import io

from PIL import Image
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from comments.models import Comment
from posts.models import Post, Report

# Create your tests here.
User = get_user_model()


def dummy_image(name='pic.png'):
    buf = io.BytesIO()
    Image.new('RGB', (50, 50), color='blue').save(buf, 'PNG')
    buf.seek(0)
    return SimpleUploadedFile(name, buf.read(), content_type='image/png')


class PostsTests(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='test1', password='pass1234')
        self.user2 = User.objects.create_user(username='test2', password='pass1234')
        self.admin = User.objects.create_user(username='test3', password='pass1234')

        admins, _ = Group.objects.get_or_create(name='Admins')
        self.admin.groups.add(admins)

        self.post = Post.objects.create(author=self.user1.profile, image=dummy_image())

    def test_post_list_page_loads(self):
        res = self.client.get(reverse('post-list'))
        self.assertEqual(res.status_code, 200)

    def test_other_user_cannot_delete_post(self):
        self.client.login(username='test2', password='pass1234')
        res = self.client.post(reverse('post-delete', kwargs={'pk': self.post.pk}))
        self.assertEqual(res.status_code, 403)
        self.assertTrue(Post.objects.filter(pk=self.post.pk).exists())

    def test_admin_can_delete_any_post(self):
        self.client.login(username='test3', password='pass1234')
        res = self.client.post(reverse('post-delete', kwargs={'pk': self.post.pk}))
        self.assertEqual(res.status_code, 302)
        self.assertFalse(Post.objects.filter(pk=self.post.pk).exists())

    def test_user_can_add_comment(self):
        self.client.login(username='test2', password='pass1234')
        res = self.client.post(reverse('post-details', kwargs={'pk': self.post.pk}), {
            'text': 'nice post',
        })
        self.assertEqual(res.status_code, 302)
        self.assertTrue(Comment.objects.filter(post=self.post, text='nice post').exists())

    def test_other_user_cannot_delete_comment(self):
        comment = Comment.objects.create(post=self.post, author=self.user1.profile, text='my comment')
        self.client.login(username='test2', password='pass1234')
        res = self.client.post(reverse('comment-delete', kwargs={'pk': comment.pk}))
        self.assertEqual(res.status_code, 403)
        self.assertTrue(Comment.objects.filter(pk=comment.pk).exists())

    def test_regular_user_cannot_open_reports(self):
        self.client.login(username='test2', password='pass1234')
        res = self.client.get(reverse('report-list'))
        self.assertEqual(res.status_code, 403)

    def test_admin_can_view_and_resolve_report(self):
        report = Report.objects.create(
            post=self.post,
            reporter=self.user2.profile,
            reason='spam',
            details='spam post',
        )
        self.client.login(username='test3', password='pass1234')

        res = self.client.get(reverse('report-list'))
        self.assertEqual(res.status_code, 200)

        res = self.client.post(reverse('report-resolve', kwargs={'pk': report.pk}), {
            'is_resolved': True,
        })
        self.assertEqual(res.status_code, 302)
        report.refresh_from_db()
        self.assertTrue(report.is_resolved)