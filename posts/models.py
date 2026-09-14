import uuid
from django.db import models
from django.utils.text import slugify
from django.conf import settings
from unidecode import unidecode

# --- АБСТРАКТНАЯ БАЗОВАЯ МОДЕЛЬ ---
class TimeStampedModel(models.Model):
    """
    Абстрактный базовый класс. 
    Обеспечивает дочерние классы полями даты создания и изменения.
    """
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата изменения")

    class Meta:
        abstract = True


# --- МОДЕЛЬ ТЕГА ---
class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Название")
    slug = models.SlugField(max_length=50, unique=True, verbose_name="URL-имя")

    class Meta:
        verbose_name = "Тег"
        verbose_name_plural = "Теги"

    def __str__(self):
        return self.name


# --- БАЗОВАЯ МОДЕЛЬ ПУБЛИКАЦИИ ---
class Post(TimeStampedModel):
    """
    Модель публикации (Статьи).
    Наследует created_at и updated_at от TimeStampedModel.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    cover_image = models.ImageField(
        upload_to='posts/covers/%Y/%m/', 
        blank=True, 
        null=True, 
        verbose_name="Обложка"
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='posts', 
        verbose_name='Автор'
    )
    title = models.CharField(max_length=255, verbose_name="Заголовок")
    slug = models.SlugField(max_length=255, unique=True, verbose_name="URL-слаг")
    content = models.TextField(verbose_name="Содержимое публикации")
    
    # Переименовано в tags (множественное число) для семантики
    tags = models.ManyToManyField(Tag, blank=True, related_name="posts", verbose_name="Теги")
    likes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='liked_posts', blank=True, verbose_name="Лайки")
    is_published = models.BooleanField(default=True, db_index=True, verbose_name="Опубликовано")

    class Meta:
        verbose_name = "Публикация"
        verbose_name_plural = "Публикации"
        ordering = ['-created_at']

    def __str__(self) -> str:
        return self.title

    def total_likes(self):
        return self.likes.count()

    def save(self, *args, **kwargs):
        # Автоматическая генерация уникального слага при создании
        if not self.slug:
            base_slug = slugify(unidecode(self.title))
            slug = base_slug
            # Простая защита от дубликатов слага в БД
            num = 1
            while Post.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{num}"
                num += 1
            self.slug = slug
            
        super().save(*args, **kwargs)


# --- МОДЕЛЬ КОММЕНТАРИЯ ---
class Comment(TimeStampedModel):  # Теперь наследуется от TimeStampedModel
    post = models.ForeignKey(
        Post, 
        on_delete=models.CASCADE, 
        related_name='comments', 
        verbose_name='Статья'
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='comments', 
        verbose_name='Автор'
    )
    body = models.TextField(max_length=500, verbose_name='Текст комментария')

    class Meta:
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'  # Исправлено множественное число
        ordering = ['-created_at']

    def __str__(self):
        return f"Комментарий от {self.author.username} к {self.post.title}"
