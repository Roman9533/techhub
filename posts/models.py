from django.db import models
from django.utils.text import slugify
from django.contrib.auth.models import User
from django.conf import settings
from unidecode import unidecode
import uuid


# --- АБСТРАКТНАЯ БАЗОВАЯ МОДЕЛЬ ---
class TimeStampedModel(models.Model):
    """
    АБСТРАКТНАЯ БАЗОВЫЙ КЛАСС.
    Обеспечивает дочерние классы полями даты создания и изменения.
    """
    # auto_now_add=True: Записывает время ТОЛЬКО при SQL INSERT
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="Дата создания")
    # auto_now=True: Обновляет время при КАЖДОМ вызове метода .save() (SQL UPDATE)
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата изменения")

    class Meta:
        # КРИТИЧЕСКИЙ ВАЖНЫЙ ФЛАГ. Запрещает создание таблицы в БД.
        abstract = True


# --- БАЗОВАЯ МОДЕЛЬ ПУБЛИКАЦИИ ---
class Post(TimeStampedModel):
    """
        Модель публикации (Статьи)
        Наследует created_at и updated_at от TimeStampedModel
    """
    # editable=False: Запрещает изменение ID в админке или формах.
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    cover_image = models.ImageField(
        upload_to='posts/covers/%Y/%m/',
        blank=True,
        null=True,
        verbose_name="Обложка"
    )

    # settings.AUTH_USER_MODEL: вернет строку 'auth.User'
    # on_delete=models.CASCADE: если удалят пользователя, все его статьи исчезнут из базы
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='posts', verbose_name='Автор')
    title = models.CharField(max_length=255, verbose_name="Заголовок")
    # allow_unicode=True: позволяет использовать кирилцу в URL
    slug = models.SlugField(max_length=255, unique=True, verbose_name="URL-слаг")
    content = models.TextField(verbose_name="Содержимое публикации")
    likes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='liked_posts', blank=True)
    is_published = models.BooleanField(default=True, db_index=True, verbose_name="Опубликовано")

    class Meta:
        verbose_name = "Публикация"
        verbose_name_plural = "Публикации"
        ordering = ['-created_at']

    def __str__(self) -> str:
        return self.title
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(unidecode(self.title))
        super().save(*args, **kwargs)


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments', verbose_name='Статья')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comments', verbose_name='Автор')
    body = models.TextField(max_length=500, verbose_name='Текст комунтарил')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Время создания')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарий'

    def __str__(self):
        return f"Коментарий от {self.author.username} к {self.post.title}"


        