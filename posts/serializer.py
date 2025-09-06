from rest_framework import serializers

from .models import Post, Comment, Like


class PostSerializer(serializers.ModelSerializer):
    author = serializers.ReadOnlyField(source = 'author.username')
    media = serializers.SerializerMethodField()
    hashtags = serializers.SlugRelatedField(
        many = True, read_only = True, slug_field = 'name'
    )
    tagged_users = serializers.SlugRelatedField(
        many = True, read_only = True, slug_field = 'username'
    )
    comment_count = serializers.SerializerMethodField()
    likes_count = serializers.SerializerMethodField()
    current_user_liked = serializers.SerializerMethodField()
    shared_from = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = ['id', 'content', 'author', 'timestamp', 'media', 'likes_count', 'comment_count', 'current_user_liked',
                  "shared_from", 'hashtags', 'tagged_users']
        read_only_fields = [
            'id', 'author', 'likes_count', 'comment_count', 'timestamp',
        ]

    def validate_content(self, content):
        if not content.strip():
            raise serializers.ValidationError('Content can not be empty.')
        return content

    def get_media(self, obj):
        request = self.context.get('request')

        if obj.media:
            return request.build_absolute_uri(obj.media.url)
        return None

    def get_comment_count(self, obj):
        return obj.comments.count()

    def get_likes_count(self, obj):
        return obj.likes.count()

    def get_current_user_liked(self, obj):
        user = self.context.get('request').user
        if user.is_anonymous:
            return False
        return obj.likes.filter(user = user).exists()

    def get_shared_from(self, post_obj):
        if post_obj.shared_from:
            return {
                "id": post_obj.shared_from.id,
                "author": post_obj.shared_from.author.username,
                "content": post_obj.shared_from.content,
                "created_at": post_obj.shared_from.timestamp,
            }
        return None


# Like
class LikeSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source = "user.username")

    class Meta:
        model = Like
        fields = ["id", "user", "post", "created_at"]


# Comment
class CommentSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source = "user.username")

    class Meta:
        model = Comment
        fields = ["id", "user", "post", "content", "created_at"]
