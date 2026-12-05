from django.urls import path

from posts.views import PostListView, PostCreateView, PostDetailView, PostEditView, PostDeleteView, \
    PostFavoriteToggleView, ReportCreateView, ReportListView, ReportResolveView

urlpatterns = [
    path('', PostListView.as_view(), name='post-list'),
    path('create/', PostCreateView.as_view(), name='post-create'),
    path('<int:pk>/', PostDetailView.as_view(), name='post-details'),
    path('<int:pk>/edit/', PostEditView.as_view(), name='post-edit'),
    path('<int:pk>/delete/', PostDeleteView.as_view(), name='post-delete'),
    path('<int:pk>/favorite/', PostFavoriteToggleView.as_view(), name='post-favorite'),
    path('<int:pk>/report/', ReportCreateView.as_view(), name='post-report'),
    path('reports/', ReportListView.as_view(), name='report-list'),
    path('reports/<int:pk>/resolve/', ReportResolveView.as_view(), name='report-resolve'),
]