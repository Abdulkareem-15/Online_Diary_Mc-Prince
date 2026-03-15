from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Wedding(models.Model):
    """Harusi moja - kila harusi ina album zake"""

    mc = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='weddings',
        verbose_name='MC'
    )
    bride_name = models.CharField(max_length=100, verbose_name='Jina la Bibi')
    groom_name = models.CharField(max_length=100, verbose_name='Jina la Bwana')
    wedding_date = models.DateField(verbose_name='Tarehe ya Harusi')
    location = models.CharField(max_length=200, verbose_name='Mahali')
    description = models.TextField(blank=True, verbose_name='Maelezo')
    cover_image = models.ImageField(
        upload_to='weddings/covers/',
        blank=True,
        null=True,
        verbose_name='Picha ya Jalada'
    )
    is_public = models.BooleanField(
        default=True,
        verbose_name='Inaonekana kwa wageni'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Harusi'
        verbose_name_plural = 'Harusi'
        ordering = ['-wedding_date']

    def __str__(self):
        return f"{self.bride_name} & {self.groom_name} — {self.wedding_date}"

    @property
    def total_photos(self):
        return self.photos.count()

    @property
    def total_videos(self):
        return self.videos.count()


class Album(models.Model):
    """Album ndani ya harusi — kwa mfano 'Ceremony', 'Reception', 'Pre-wedding'"""

    wedding = models.ForeignKey(
        Wedding,
        on_delete=models.CASCADE,
        related_name='albums',
        verbose_name='Harusi'
    )
    name = models.CharField(max_length=100, verbose_name='Jina la Album')
    description = models.TextField(blank=True, verbose_name='Maelezo')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Album'
        verbose_name_plural = 'Albums'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} — {self.wedding}"

    @property
    def cover_photo(self):
        return self.photos.first()


class Photo(models.Model):
    """Picha moja ndani ya album"""

    wedding = models.ForeignKey(
        Wedding,
        on_delete=models.CASCADE,
        related_name='photos'
    )
    album = models.ForeignKey(
        Album,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='photos',
        verbose_name='Album'
    )
    image = models.ImageField(
        upload_to='photos/%Y/%m/',
        verbose_name='Picha'
    )
    caption = models.CharField(
        max_length=255,
        blank=True,
        verbose_name='Maelezo mafupi'
    )
    is_favourite = models.BooleanField(
        default=False,
        verbose_name='Picha bora'
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Picha'
        verbose_name_plural = 'Picha'
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"Picha ya {self.wedding} — {self.uploaded_at.date()}"


class Video(models.Model):
    """Video moja ya harusi"""

    CATEGORY_CHOICES = [
        ('highlight', 'Highlight / Best moments'),
        ('ceremony', 'Sherehe kuu'),
        ('reception', 'Reception / Karamu'),
        ('behind_scenes', 'Nyuma ya pazia'),
        ('other', 'Nyingine'),
    ]

    wedding = models.ForeignKey(
        Wedding,
        on_delete=models.CASCADE,
        related_name='videos'
    )
    title = models.CharField(max_length=200, verbose_name='Kichwa cha Video')
    video_file = models.FileField(
        upload_to='videos/%Y/%m/',
        verbose_name='Faili la Video'
    )
    thumbnail = models.ImageField(
        upload_to='thumbnails/%Y/%m/',
        blank=True,
        null=True,
        verbose_name='Picha ya Video'
    )
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default='highlight',
        verbose_name='Aina'
    )
    duration_seconds = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name='Muda (sekunde)'
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Video'
        verbose_name_plural = 'Videos'
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.title} — {self.wedding}"

    @property
    def duration_display(self):
        if not self.duration_seconds:
            return ''
        mins = self.duration_seconds // 60
        secs = self.duration_seconds % 60
        return f"{mins}:{secs:02d}"

# Create your models here.
