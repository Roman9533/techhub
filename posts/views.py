from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Post
from .forms import PostForm

def post_list_view(request):
    posts = Post.objects.filter(is_published=True).select_related('author')

    context = {
        'posts': posts,
    }

    return render(request, 'posts/post_list.html', context)

def post_detail_view(request, post_slug):
    post = get_object_or_404(Post, slug=post_slug, is_published=True)

    context = {
        'posts': post,
    }

    return render(request, 'posts/post_detail.html', context)

@login_required
def post_create_view(request):
    if request.method == 'POST':
        form = PostForm(request.POST)

        if form.is_valid():
            new_post = form.save(commit=False)
            # Вручную добавляем текущего авторизованного пользователя как автора
            new_post.author = request.user
            new_post.save()

            return redirect('posts:detail', post_slug=new_post.slug)
    else:
        form = PostForm()

    context = {
        'form': form
    }
    return render(request, 'posts/post_form.html', context)
