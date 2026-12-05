from rest_framework import generics
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from api.permissions import IsAuthorOrAdminOrReadOnly
from api.serializers import PostSerializer
from posts.models import Post


class PostListCreateAPIView(generics.ListCreateAPIView):
    queryset = Post.objects.select_related('author__user').prefetch_related('tags').order_by('-created_at')
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user.profile)


class PostDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Post.objects.select_related('author__user').prefetch_related('tags')
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrAdminOrReadOnly]