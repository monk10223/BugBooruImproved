from rest_framework import serializers

from posts.models import Post
from tags.models import Tag


class PostSerializer(serializers.ModelSerializer):
    author = serializers.ReadOnlyField(source='author.user.username')
    tags = serializers.SlugRelatedField(
        many=True,
        slug_field='name',
        queryset=Tag.objects.all(),
        required=False,
    )

    class Meta:
        model = Post
        fields = ['id', 'author', 'image', 'tags', 'created_at']
        read_only_fields = ['author', 'created_at']