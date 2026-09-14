from django.urls import path
from . import views

app_name = 'posts'

urlpatterns = [
    path('', views.post_list_view, name="list"),
    path('tag/<slug:tag_slug>/', views.post_list_view, name='post_list_by_tag'),
    path('authors/', views.author_list_view, name='authors_list'),
    path('api/search/', views.api_search_posts, name='api_search_posts'),
    path('create/', views.post_create_view, name='create'),
    path('<slug:post_slug>/', views.post_detail_view, name='detail'),
    path('<slug:post_slug>/update/', views.post_update_view, name='update'),
    path('<slug:post_slug>/delete/', views.post_delete_view, name='delete'),
    path('<slug:post_slug>/like/', views.post_like_view, name='like'),
]