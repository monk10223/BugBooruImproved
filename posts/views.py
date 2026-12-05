from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import redirect_to_login
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView
from django.views.generic.edit import FormMixin

from bugbooruimproved.mixins import AuthorOrAdminMixin
from comments.forms import CommentForm
from posts.forms import SearchForm, PostCreateForm, PostEditForm, ReportCreateForm, ReportResolveForm
from posts.models import Post, Report
from tags.models import Tag


# Create your views here.
class PostListView(ListView):
    model = Post
    template_name = 'posts/posts.html'
    context_object_name = 'posts'
    ordering = '-created_at'
    paginate_by = 30

    def get_queryset(self):
        queryset = super().get_queryset()

        form = SearchForm(self.request.GET)
        if form.is_valid():
            for tag in form.get_tags():
                queryset = queryset.filter(tags__name=tag)
        return queryset.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['sidebar_tags'] = (
            Tag.objects
            .filter(posts__in=self.object_list)
            .annotate(post_count=Count('posts', distinct=True))
            .order_by('-post_count')[:30]
        )
        return context


class PostDetailView(FormMixin, DetailView):
    model = Post
    template_name = 'posts/post-details.html'
    context_object_name = 'post'
    form_class = CommentForm

    def get_queryset(self):
        return super().get_queryset().select_related('author__user')

    def get_success_url(self):
        return reverse('post-details', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comments'] = (
            self.object.comments
            .select_related('author__user')
            .order_by('-created_at')
        )
        return context

    def post(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())

        self.object = self.get_object()
        form = self.get_form()
        if form.is_valid():
            return self.form_valid(form)
        return self.form_invalid(form)

    def form_valid(self, form):
        comment = form.save(commit=False)
        comment.post = self.object
        comment.author = self.request.user.profile
        comment.save()
        return super().form_valid(form)


class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    template_name = 'posts/post-create.html'
    form_class = PostCreateForm

    def form_valid(self, form):
        form.instance.author = self.request.user.profile
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('post-details', kwargs={'pk': self.object.pk})


class PostEditView(LoginRequiredMixin, UpdateView):
    model = Post
    template_name = 'posts/post-edit.html'
    form_class = PostEditForm

    def get_success_url(self):
        return reverse('post-details', kwargs={'pk': self.object.pk})


class PostDeleteView(AuthorOrAdminMixin, DeleteView):
    model = Post
    template_name = 'posts/post-delete.html'
    context_object_name = 'post'
    success_url = reverse_lazy('post-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tags'] = ', '.join(t.name for t in self.object.tags.all())
        return context


class PostFavoriteToggleView(LoginRequiredMixin, View):
    def post(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        profile = request.user.profile

        if profile.favorites.filter(pk=post.pk).exists():
            profile.favorites.remove(post)
        else:
            profile.favorites.add(post)

        return redirect('post-details', pk=post.pk)


class ReportCreateView(LoginRequiredMixin, CreateView):
    model = Report
    form_class = ReportCreateForm
    template_name = 'posts/report-create.html'

    def form_valid(self, form):
        form.instance.post = get_object_or_404(Post, pk=self.kwargs['pk'])
        form.instance.reporter = self.request.user.profile
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('post-details', kwargs={'pk': self.kwargs['pk']})


class ReportListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = Report
    template_name = 'posts/report-list.html'
    context_object_name = 'reports'
    queryset = Report.objects.select_related('post', 'reporter__user').order_by('is_resolved', '-created_at')

    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser


class ReportResolveView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Report
    form_class = ReportResolveForm
    template_name = 'posts/report-resolve.html'
    success_url = reverse_lazy('report-list')

    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser