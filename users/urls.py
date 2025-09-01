from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView, TokenRefreshView
)
from . import views

urlpatterns = [
    path('register/', views.UserRegisterView.as_view(), name = 'user_register'),
    path('login/', TokenObtainPairView.as_view(), name = 'login'),
    path('token/refresh/', TokenRefreshView.as_view(), name = 'token_refresh'),
    path('profile/', views.UserProfileView.as_view(), name = 'profile'),
    
    path("follow/", views.FollowView.as_view(), name = "follow"),
    path("unfollow/<str:username>/", views.UnfollowView.as_view(), name = "unfollow"),
]
