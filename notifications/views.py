from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated

from .serializer import NotificationSerializer
from .models import Notification


class NotificaitonListView(ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(recipient = self.request.user)
