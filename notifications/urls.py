from django.urls import path

from .views import NotificaitonListView

urlpatterns = [
    path('', NotificaitonListView.as_view(), name = 'notifications'),
]
