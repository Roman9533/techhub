from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/edit/', views.profile_edit_view, name='profile_edit'),
    path('author/<str:username>/', views.author_profile_view, name='profile'),
    path('follow/<str:username>/', views.follow_toggle_view, name='follow')
]
