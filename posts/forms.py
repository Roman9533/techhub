from django import forms
from .models import Post, Comment

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'cover_image', 'tags', 'content', 'is_published']

    widgets = {
        'cover_image': forms.ClearableFileInput(attrs={
            'class': 'w-full px-4 py-2 text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100 cursor-pointer',
            'id': 'image-upload-input'
        }),
        'title': forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 rounded-xl border border-slate-300 focus:border-blue-500 focus:ring-2 outline-none transition-all',
            'placeholder': 'Например: Архитектура микросервисов'
        }),
        'content': forms.Textarea(attrs={
            'class': 'w-full px-4 py-3 rounded-xl border border-slate-300 focus:border-blue-500 focus:ring-2 outline-none transition-all',
            'placeholder': 'Напишите текст статьи здесь...'
        }),
        'tags': forms.SelectMultiple(attrs={
            'class': 'w-full px-4 py-3 rounded-x1 border border-slate-300 focus:border-blue-500 focus:ring-2 outline-none transition-all',
            'size': '3',
        }),
        'is_published': forms.CheckboxInput(attrs={
            'class': 'w-5 h-5 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 cursor-pointer'
        })
    }

    labels = {
        'title': 'Заголовок публикации',
        'content': 'Текст публикации',
        'is_published': 'Опубликовать сразу?',
        'tags': 'Выберите тэги'
    }

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['body']
        widgets = {
            'body': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-slate-300 focus:border-blue-500 focus:ring-2 focus:ring-blue-200 outline-none transition-all resize-none',
                'placeholder': 'Навписать комментарий...',
                'rows': 3,
            })
        }
        labels = {
            'body': ''
        } 