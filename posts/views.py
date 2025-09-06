from django.db.models.aggregates import Count
from django.template.context_processors import request
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView, ListAPIView, CreateAPIView, \
    DestroyAPIView, get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from rest_framework.response import Response
from django.db.models import Q
from rest_framework.views import APIView

from notifications.models import Notification
from .models import Post, Comment, Like, Hashtag
from .pagination import PostPagination
from .permissions import IsOwnerOrReadOnly
from .serializer import PostSerializer, CommentSerializer, LikeSerializer
from .utils import handle_post_tags


# Create your views here.
class PostListCreateView(ListCreateAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = PostPagination

    def get_queryset(self):
        return Post.objects.filter(author = self.request.user)

    def perform_create(self, serializer):
        post = serializer.save(author = self.request.user)
        handle_post_tags(post, post.content)

    def get_serializer_context(self):
        return {
            "request": self.request,
        }


class PostDetailView(RetrieveUpdateDestroyAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]

    def get_serializer_context(self):
        return {
            "request": self.request,
        }


# Like views
class LikeView(CreateAPIView):
    queryset = Like.objects.all()
    serializer_class = LikeSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        like = serializer.save(user = self.request.user)

        #         create a notification
        Notification.objects.create(
            sender = self.request.user,
            recipient = like.post.author,
            notifcation_type = 'like',
            post = like.post
        )


# UNlike View
class UnlikeView(DestroyAPIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, post_id):
        like = Like.objects.filter(user = request.user, post_id = post_id).first()
        if not like:
            return Response({"error": "You haven't liked this post"}, status = status.HTTP_400_BAD_REQUEST)
        like.delete()
        return Response({"success": "Post unliked"}, status = status.HTTP_204_NO_CONTENT)


# Comment views
class CommentCreateView(CreateAPIView):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        comment = serializer.save(user = self.request.user)
        # create a notification on comment
        Notification.objects.create(
            sender = self.request.user,
            recipient = comment.post.author,
            notification_type = "comment",
            post = comment.post
        )


class FeedView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        # Users the current user follows
        following_users = user.following.values_list('following', flat = True)

        # Get posts from followed users
        posts = Post.objects.filter(
            Q(author__in = following_users) | Q(author = user)
        ).order_by('-timestamp')

        # --- Sorting ---
        sort_by = request.query_params.get('sort', 'date')

        if sort_by == 'popularity':
            posts = posts.annotate(
                likes_count = Count('likes', distinct = True),
                comments_count = Count('comments', distinct = True)
            ).order_by('-likes_count', '-comments_count', '-timestamp')
        else:
            posts = posts.order_by('-timestamp')

        # --- Filtering by keyword or date ---
        keyword = request.query_params.get('search')

        if keyword:
            posts = posts.filter(Q(content__icontains = keyword))

        date_filter = request.query_params.get('date')
        if date_filter:
            posts = posts.filter(created_at__date = date_filter)

        #         pagination
        paginator = PostPagination()
        result_page = paginator.paginate_queryset(posts, request)

        serializer = PostSerializer(result_page, many = True, context = {'request': request})
        return paginator.get_paginated_response(serializer.data)


class PostRepostView(CreateAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        post_id = kwargs.get('pk')

        try:
            original_post = Post.objects.get(id = post_id)
        except Post.DoesNotExist:
            return Response(
                {
                    "error": "Post not found",
                }, status = status.HTTP_404_NOT_FOUND
            )

        #         prevent from reposting own post
        if original_post.author == request.user:
            return Response(
                {
                    "error": "You can not repost your own post",
                }
            )

        #         create a repost
        repost = Post.objects.create(
            author = request.user,
            shared_from = original_post
        )

        serializer = self.get_serializer(repost, context = {'request': request})

        return Response(serializer.data, status = status.HTTP_201_CREATED)


class HashtagPostsView(ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        hashtag_name = self.kwargs['hashtag']
        hashtag = get_object_or_404(Hashtag, name = hashtag_name.lower())
        return hashtag.posts.all()


class MentionPostsView(ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return self.request.user.tagged_posts.all()
