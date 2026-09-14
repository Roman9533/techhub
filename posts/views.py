from django.core.paginator import Paginator
from django.template.loader import render_to_string
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseForbidden
from django.shortcuts import render
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Q, Count
from .models import Post, Tag
from .forms import PostForm, CommentForm

def post_list_view(request, tag_slug=None):
    feed_type = request.GET.get('feed', 'all')
    author_username = request.GET.get('author')
    tag_slug = request.GET.get('tag')
    tag = None 

    if author_username:
        # Если передан автор, показываем только его опубликованные статьи
        posts_request = Post.objects.filter(
            is_published=True, 
            author__username=author_username
        ).order_by('-created_at')
    elif feed_type == 'following' and request.user.is_authenticated:
        posts_request = Post.objects.filter(
            is_published=True,
            author__profile__in=request.user.profile.follows.all()
        ).order_by('-created_at')
    else:
        posts_request = Post.objects.filter(is_published=True).order_by('-created_at')

    if tag_slug:
        tag = get_object_or_404(Tag, slug=tag_slug)
        posts_request = posts_request.filter(tags__in=[tag])

    paginator = Paginator(posts_request, 5)

    page_number = request.GET.get('page', 1)

    page_obj = paginator.get_page(page_number)

    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    if is_ajax:
        html = render_to_string('includes/post_card.html', {'posts': page_obj}, request=request)

        return JsonResponse({
            'html': html,
            'has_next': page_obj.has_next()
        })

    context = {

        'posts': page_obj,
        'feed_type': feed_type,
        'selected_author': author_username,
        'tag': tag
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
            form.save_m2m()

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

    return redirect(request.META.get('HTTP_REFERER', 'posts:list'))

def api_search_posts(request):
    query = request.GET.get('q','').strip()

    if len(query) < 2:
        return JsonResponse({'results': []})

    posts = Post.objects.filter(
        Q(title__icontains=query) | Q(content__icontains=query),
        is_published=True


    ).order_by('-created_at')[:5]

    results = []
    for post in posts:
        results.append({
            'title': post.title,
            'url': f"/{post.slug}/",
            'image': post.cover_image.url if post.cover_image else '/static/images/placeholder.jpg',
            'author': post.author.username
        })
    return JsonResponse({'results': results})


def author_list_view(request):
    User = get_user_model()
    
    
    authors = User.objects.annotate(
        posts_count=Count('posts', filter=Q(posts__is_published=True))
    ).filter(posts_count__gt=0).order_by('-posts_count')
    
    return render(request, 'posts/authors_list.html', {'authors': authors})


