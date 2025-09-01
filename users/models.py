import uuid
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models

from .manager import UserManager


class User(AbstractBaseUser):
    id = models.UUIDField(primary_key = True, default = uuid.uuid4, editable = False)
    username = models.CharField(unique = True)
    email = models.EmailField(unique = True)
    bio = models.TextField(blank = True, null = True)
    profile_picture = models.URLField(blank = True, null = True)
    is_verified = models.BooleanField(default = False)  # email verification flag
    is_superuser = models.BooleanField(default = False)
    created_at = models.DateTimeField(auto_now_add = True)
    updated_at = models.DateTimeField(auto_now = True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    objects = UserManager()

    def __str__(self):
        return f'{self.username} - {self.email}'


# Create your models here.
class Follow(models.Model):
    follower = models.ForeignKey(User, related_name = 'followers', on_delete = models.CASCADE)
    following = models.ForeignKey(User, related_name = 'following', on_delete = models.CASCADE)
    created_at = models.DateTimeField(auto_now_add = True)

    class Meta:
        unique_together = ("follower", "following")
