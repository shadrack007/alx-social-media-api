import re

from django.contrib.auth import get_user_model

User = get_user_model()

from .models import Hashtag
from notifications.models import Notification


def extract_hashtags_and_mentions(content):
    hashtags = re.findall(r"#(\w+)", content)
    mentions = re.findall(r"@(\w+)", content)
    return hashtags, mentions


def handle_post_tags(post, content):
    hashtags, mentions = extract_hashtags_and_mentions(content)

    # save hashtags
    for tag in hashtags:
        hashtag, created = Hashtag.objects.get_or_create(name = tag.lower())
        post.hashtags.add(hashtag)

    # save mentions
    for username in mentions:
        try:
            user = User.objects.get(username = username)

            post.tagged_users.add(user)
            Notification.objects.create(
                sender = post.author,
                recipient = user,
                notification_type = "mention",
                post = post
            )
        except User.DoesNotExist:
            continue
