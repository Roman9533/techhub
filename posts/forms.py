from django import forms
from .models import Post

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'content', 'is_published']

    widgets = {
        'title': forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 rounded=xl border border-slate-300 focus:border-blue-500 focus:ring-2 outline-none transition-all',
            'placeholder': 'Например: Архитектура микросервисов'
        }),
        'content': forms.Textarea(attrs={
            'class': 'w-full px-4 py-3 rounded=xl border border-slate-300 focus:border-blue-500 focus:ring-2 outline-none transition-all',
            'placeholder': 'Напишите текст статьи здесь...'
        }),
        'is_published': forms.CheckboxInput(attrs={
            'class': 'w-5 h-5 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500 cursor-pointer'
        })
    }

    labels = {
        'title': 'Заголовок публикации',
        'content': 'Текст публикации',
        'is_published': 'Опубликовать сразу?'
    }