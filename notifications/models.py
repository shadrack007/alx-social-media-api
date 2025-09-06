from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()

from posts.models import Post


# Create your models here.
class Notification(models.Model):
    NOTIFICATION_TYPES = (
        ('follow', 'Follow'),
        ('like', 'Like'),
        ('comment', 'Comment'),
        ('mention', 'Mention'),
    )

    sender = models.ForeignKey(User, on_delete = models.CASCADE, related_name = 'sent_notificaitons')
    recipient = models.ForeignKey(User, on_delete = models.CASCADE, related_name = 'notifications')
    notification_type = models.CharField(max_length = 20, choices = NOTIFICATION_TYPES)
    post = models.ForeignKey(Post, on_delete = models.CASCADE, null = True, blank = True)
    is_read = models.BooleanField(default = False)
    created_at = models.DateTimeField(auto_now_add = True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.sender} {self.notification_type} → {self.recipient}"
