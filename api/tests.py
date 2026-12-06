import io

from PIL import Image
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from posts.models import Post
from tags.models import Tag

# Create your tests here.
User = get_user_model()


def dummy_image(name='pic.png'):
    buf = io.BytesIO()
    Image.new('RGB', (50, 50), color='red').save(buf, 'PNG')
    buf.seek(0)
    return SimpleUploadedFile(name, buf.read(), content_type='image/png')


class PostAPITests(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='test1', password='pass1234')
        self.user2 = User.objects.create_user(username='test2', password='pass1234')
        self.admin = User.objects.create_user(username='test3', password='pass1234')

        admins, _ = Group.objects.get_or_create(name='Admins')
        self.admin.groups.add(admins)

        self.post = Post.objects.create(author=self.user1.profile, image=dummy_image())

    def test_get_posts_returns_200(self):
        res = self.client.get(reverse('api-post-list'))
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_guest_cannot_create_post(self):
        res = self.client.post(reverse('api-post-list'), {'image': dummy_image()})
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_other_user_cannot_delete_post_via_api(self):
        self.client.force_authenticate(user=self.user2)
        res = self.client.delete(reverse('api-post-detail', kwargs={'pk': self.post.pk}))
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_delete_post_via_api(self):
        self.client.force_authenticate(user=self.admin)
        res = self.client.delete(reverse('api-post-detail', kwargs={'pk': self.post.pk}))
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Post.objects.filter(pk=self.post.pk).exists())