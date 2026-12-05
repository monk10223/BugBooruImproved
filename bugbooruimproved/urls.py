"""
URL configuration for bugbooruimproved project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

import posts
from bugbooruimproved import settings
from bugbooruimproved.views import homepage_redirect, HomepageView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', homepage_redirect),
    path('home/', HomepageView.as_view(), name='home'),
    path('account/', include('accounts.urls')),
    path('posts/', include('posts.urls')),
    path('comments/', include('comments.urls')),
    path('tags/', include('tags.urls')),
    path('api/', include('api.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)