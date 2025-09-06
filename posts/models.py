from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()


# Create your models here.
class Post(models.Model):
    author = models.ForeignKey(User, on_delete = models.CASCADE, related_name = 'posts')
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add = True)
    media = models.ImageField(upload_to = 'post_media/', blank = True, null = True)  # optional image/video link
    # Field for reposts
    shared_from = models.ForeignKey('self', on_delete = models.SET_NULL, null = True, blank = True)

    hashtags = models.ManyToManyField('Hashtag', related_name = 'posts', blank = True)
    tagged_users = models.ManyToManyField(User, related_name = 'tagged_posts', blank = True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f'{self.author.username} : {self.content[:30]}'


class Like(models.Model):
    user = models.ForeignKey(User, related_name = "likes", on_delete = models.CASCADE)
    post = models.ForeignKey(Post, related_name = "likes", on_delete = models.CASCADE)
    created_at = models.DateTimeField(auto_now_add = True)

    class Meta:
        unique_together = ("user", "post")  # user can like a post only once


# Comment system
class Comment(models.Model):
    user = models.ForeignKey(User, related_name = "comments", on_delete = models.CASCADE)
    post = models.ForeignKey(Post, related_name = "comments", on_delete = models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add = True)

    def __str__(self):
        return f"{self.user.username} on {self.post.id}"


class Hashtag(models.Model):
    name = models.CharField(max_length = 100, unique = True)
    created_at = models.DateTimeField(auto_now_add = True)

    def __str__(self):
        return f"#{self.name}"
