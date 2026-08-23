from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from .models import Post
from .forms import PostForm, CommentForm

def post_list_view(request):
    feed_type = request.GET.get('feed', 'all')

    if feed_type == 'following' and request.user.is_authenticated:
        posts = Post.objects.filter(
            is_published=True,
            author__profile__in=request.user.profile.follows.all()
        ).order_by('-created_at')
    else:
        posts = Post.objects.filter(is_published=True).order_by('-created_at')

    context = {
        'posts': posts,
        'feed_type': feed_type
    }

    return render(request, 'posts/post_list.html', context)

def post_detail_view(request, post_slug):
    post = get_object_or_404(Post, slug=post_slug, is_published=True)
    comments = post.comments.all()

    if request.method == 'POST':
        if request.user.is_authenticated:
            form = CommentForm(request.POST)
            if form.is_valid():
                new_comment = form.save(commit=False)
                new_comment.post = post
                new_comment.author = request.user
                new_comment.save()

                return redirect('posts:detail', post_slug=post.slug)
        else:
            return redirect('users:login')
    else:
        form = CommentForm()
        
    context = {
        'posts': post,
        'comments': comments,
        'form': form,
    }

    return render(request, 'posts/post_detail.html', context)

@login_required
def post_create_view(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)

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


@login_required
def post_update_view(request, post_slug):
    post = get_object_or_404(Post, slug=post_slug)

    if post.author != request.user:
        return HttpResponseForbidden("Ошибка 403: У вас нет прав на редактирование чужой записи.")
    
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect('posts:detail', post_slug=post.slug)
    else:
            form = PostForm(instance=post)
        
        
    return render(request, 'posts/post_form.html', {'form': form, 'is_edit': True})
    
      
@login_required
def post_delete_view(request, post_slug):
    post = get_object_or_404(Post, slug=post_slug)

    if post.author != request.user:
        return HttpResponseForbidden("Ошибка 403: Вы не можите удалить чужую статью.")
    
    if request.method == "POST":
        post.delete()
        return redirect('posts:list')
    
    return render(request, 'posts/post_confirm_delete.html', {'post': post})

@login_required
def post_like_view(request, post_slug):
    post = get_object_or_404(Post, slug=post_slug)

    if post.likes.filter(id=request.user.id).exists():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)

    return redirect(request.META.get('HTTP_REFERER', 'users:profile'))