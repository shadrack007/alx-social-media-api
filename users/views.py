from django.contrib.auth import get_user_model
from django.template.context_processors import request
from rest_framework.exceptions import ValidationError
from rest_framework.generics import CreateAPIView, RetrieveUpdateAPIView, DestroyAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from rest_framework.response import Response

from .serializers import UserRegisterSerializer, UserProfileSerializer, FollowSerializer
from .models import Follow
from notifications.models import Notification

User = get_user_model()


class UserRegisterView(CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegisterSerializer
    permission_classes = [AllowAny]


class UserProfileView(RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


# Follow User
class FollowView(CreateAPIView):
    queryset = Follow.objects.all()
    serializer_class = FollowSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        following_user = serializer.validated_data.get("following")

        # prevent duplicate follows
        if Follow.objects.filter(follower = self.request.user, following = following_user).exists():
            raise ValidationError("You are already following this user.")

        # create the follow relation
        follow = serializer.save(follower = self.request.user)

        # get the user who is being followed
        target_user = follow.following

        # create a notification for the followed user
        Notification.objects.create(
            sender = self.request.user,
            recipient = target_user,
            notification_type = "follow"
        )


# Unfollow User
class UnfollowView(DestroyAPIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, username):
        try:
            following_user = User.objects.get(username = username)
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status = status.HTTP_404_NOT_FOUND)

        follow = Follow.objects.filter(follower = request.user, following = following_user).first()
        if not follow:
            return Response({"error": "You are not following this user"}, status = status.HTTP_400_BAD_REQUEST)

        follow.delete()
        return Response({"success": f"Unfollowed {username}"}, status = status.HTTP_204_NO_CONTENT)
