from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from accounts.models import Profile

# Create your tests here.
User = get_user_model()


class AccountsTests(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='test1', password='thisW0rks!1@WAHOO')
        self.user2 = User.objects.create_user(username='test2', password='thisW0rks!1@WAHOO')
        self.admin = User.objects.create_user(username='test3', password='thisW0rks!1@WAHOO')

        admins, _ = Group.objects.get_or_create(name='Admins')
        self.admin.groups.add(admins)

    def test_profile_created_with_user(self):
        self.assertTrue(Profile.objects.filter(user=self.user1).exists())

    def test_is_admin_property(self):
        self.assertFalse(self.user1.profile.is_admin)
        self.assertTrue(self.admin.profile.is_admin)

        staff = User.objects.create_user(username='test4', password='thisW0rks!1@WAHOO', is_staff=True)
        self.assertTrue(staff.profile.is_admin)

    def test_register_creates_user_and_profile(self):
        res = self.client.post(reverse('register'), {
            'username': 'test5',
            'password': 'thisW0rks!1@WAHOO',
            'password1': 'thisW0rks!1@WAHOO',
            'password2': 'thisW0rks!1@WAHOO',
        })
        self.assertEqual(res.status_code, 302)
        new_user = User.objects.get(username='test5')
        self.assertTrue(hasattr(new_user, 'profile'))

    def test_user_can_edit_own_profile(self):
        self.client.login(username='test1', password='thisW0rks!1@WAHOO')
        url = reverse('profile-edit', kwargs={'pk': self.user1.profile.pk})
        res = self.client.post(url, {'bio': 'hello world'})
        self.assertEqual(res.status_code, 302)
        self.user1.profile.refresh_from_db()
        self.assertEqual(self.user1.profile.bio, 'hello world')

    def test_user_cannot_edit_other_profile(self):
        self.client.login(username='test1', password='thisW0rks!1@WAHOO')
        url = reverse('profile-edit', kwargs={'pk': self.user2.profile.pk})
        res = self.client.post(url, {'bio': 'nope'})
        self.assertEqual(res.status_code, 403)

    def test_admin_can_delete_other_profile(self):
        self.client.login(username='test3', password='thisW0rks!1@WAHOO')
        url = reverse('profile-delete', kwargs={'pk': self.user2.profile.pk})
        res = self.client.post(url)
        self.assertEqual(res.status_code, 302)
        self.assertFalse(User.objects.filter(username='test2').exists())