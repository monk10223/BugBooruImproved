from django.contrib.auth import logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView
from django.db.models import Count
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy, reverse
from django.views.generic import CreateView, DetailView, UpdateView, DeleteView, ListView

from accounts.models import Profile


class ProfileRegisterView(CreateView):
    form_class = UserCreationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('login')


class ProfileLoginView(LoginView):
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        return self.get_redirect_url() or reverse(
            'profile-details',
            kwargs={'pk': self.request.user.profile.pk},
        )


class ProfileDetailsView(LoginRequiredMixin, DetailView):
    model = Profile
    template_name = 'accounts/details.html'
    context_object_name = 'profile'
    queryset = Profile.objects.select_related('user')


class ProfileUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Profile
    fields = ['avatar', 'bio']
    template_name = 'accounts/edit.html'
    context_object_name = 'profile'

    def test_func(self):
        return self.request.user == self.get_object().user

    def get_success_url(self):
        return reverse('profile-details', kwargs={'pk': self.object.pk})


class ProfileDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Profile
    template_name = 'accounts/delete.html'
    context_object_name = 'profile'
    success_url = reverse_lazy('home')

    def test_func(self):
        user = self.request.user
        return user == self.get_object().user or user.is_staff or user.is_superuser

    def form_valid(self, form):
        user = self.object.user
        if self.request.user == user:
            logout(self.request)
        user.delete()
        return HttpResponseRedirect(self.get_success_url())


class ProfileListView(LoginRequiredMixin, ListView):
    model = Profile
    template_name = 'accounts/list.html'
    context_object_name = 'profiles'
    paginate_by = 24

    def get_queryset(self):
        return (
            Profile.objects
            .select_related('user')
            .annotate(
                posts_count=Count('posts', distinct=True),
                comments_count=Count('comments', distinct=True),
            )
            .order_by('-user__date_joined')
        )