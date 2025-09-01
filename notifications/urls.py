from django.urls import path

from .views import NotificaitonListView, NotificationMarkReadView

urlpatterns = [
    path('', NotificaitonListView.as_view(), name = 'notifications'),
    path('<int:pk>/', NotificationMarkReadView.as_view(), name = 'notification_read'),
]
