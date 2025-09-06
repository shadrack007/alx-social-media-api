from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()


class Message(models.Model):
    sender = models.ForeignKey(User, related_name = 'sent_messages', on_delete = models.CASCADE)
    recipient = models.ForeignKey(User, related_name = 'received_messages', on_delete = models.CASCADE)
    content = models.TextField()
    media = models.FileField(upload_to = 'messages/media/', blank = True, null = True)
    timestamp = models.DateTimeField(auto_now_add = True)
    is_read = models.BooleanField(default = False)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"From {self.sender} to {self.recipient} at {self.timestamp}"
