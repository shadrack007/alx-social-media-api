from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

User = get_user_model()

from .models import Follow


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only = True)

    class Meta:
        model = User
        fields = ['id', "username", "email", "password"]

    def validate_password(self, password):
        validate_password(password)
        return password

    def create(self, validated_data):
        user = User.objects.create_user(
            username = validated_data['username'],
            email = validated_data['email'],
            password = validated_data['password']
        )

        return user


class UserProfileSerializer(serializers.ModelSerializer):
    following_count = serializers.SerializerMethodField()
    followers_count = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'bio', 'profile_picture', 'is_verified', 'created_at', 'updated_at',
                  'following_count', 'followers_count']
        read_only_fields = ['id', 'username', 'email', 'is_verified', 'created_at', 'updated_at', 'followers_count',
                            'following_count']

    def get_following_count(self, obj):
        return obj.following.count()

    def get_followers_count(self, obj):
        return obj.followers.count()


class FollowSerializer(serializers.ModelSerializer):
    follower = serializers.ReadOnlyField(source = "follower.username")
    following = serializers.SlugRelatedField(slug_field = "username", queryset = User.objects.all())

    class Meta:
        model = Follow
        fields = ['id', 'follower', 'following', 'created_at']

    def validate(self, data):
        if self.context["request"].user == data["following"]:
            raise serializers.ValidationError("You cannot follow yourself.")
        return data
