from django.contrib.auth.views import LogoutView
from django.urls import path

from accounts.views import ProfileRegisterView, ProfileLoginView, ProfileDetailsView, ProfileUpdateView, \
    ProfileDeleteView, ProfileListView

urlpatterns = [
    path('register/', ProfileRegisterView.as_view(), name='register'),
    path('login/', ProfileLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('details/<int:pk>/', ProfileDetailsView.as_view(), name='profile-details'),
    path('edit/<int:pk>/', ProfileUpdateView.as_view(), name='profile-edit'),
    path('profile/<int:pk>/delete/', ProfileDeleteView.as_view(), name='profile-delete'),
    path('', ProfileListView.as_view(), name='profile-list'),
]