from django.urls import path

from api.views import PostDetailAPIView, PostListCreateAPIView

urlpatterns = [
    path('posts/', PostListCreateAPIView.as_view(), name='api-post-list'),
    path('posts/<int:pk>/', PostDetailAPIView.as_view(), name='api-post-detail'),
]