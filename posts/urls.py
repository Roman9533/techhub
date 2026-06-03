from django.urls import path
from . import views

app_name = 'posts'

urlpatterns = [
    path('', views.post_list_view, name="list"),
    path('create/', views.post_create_view, name='create'),
    path('<slug:post_slug>/', views.post_detail_view, name='detail'),
]