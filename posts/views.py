from django.db.models import Count
from django.shortcuts import render
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView

from posts.forms import SearchForm
from posts.models import Post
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


class PostCreateView(CreateView):
    pass


class PostDetailView(DetailView):
    pass


class PostEditView(UpdateView):
    pass


class PostDeleteView(DeleteView):
    pass