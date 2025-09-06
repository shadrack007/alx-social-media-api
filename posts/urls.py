from django.urls import path

from .views import PostListCreateView, PostDetailView, LikeView, UnlikeView, CommentCreateView, FeedView, \
    PostRepostView, HashtagPostsView, MentionPostsView

urlpatterns = [
    path('', PostListCreateView.as_view(), name = 'post_list_create'),
    path('<int:pk>', PostDetailView.as_view(), name = 'post_detail'),
    path('feed/', FeedView.as_view(), name = 'feed'),
    path('<int:pk>/repost/', PostRepostView.as_view(), name = 'post_repost'),

    path("like/", LikeView.as_view(), name = "post_like"),
    path("unlike/<int:post_id>/", UnlikeView.as_view(), name = "post_unlike"),
    path("comment/", CommentCreateView.as_view(), name = "post_comment_create"),

    path('hashtag/<str:hashtag>/', HashtagPostsView.as_view(), name = 'hashtag-posts'),
    path('mentions/', MentionPostsView.as_view(), name = 'mention-posts'),
]
