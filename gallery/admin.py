from django.contrib import admin
from .models import Wedding, Album, Photo, Video


@admin.register(Wedding)
class WeddingAdmin(admin.ModelAdmin):
    list_display = ['bride_name', 'groom_name', 'wedding_date', 'location',
                    'total_photos', 'total_videos', 'is_public', 'mc']
    list_filter = ['is_public', 'wedding_date']
    search_fields = ['bride_name', 'groom_name', 'location']
    date_hierarchy = 'wedding_date'


@admin.register(Album)
class AlbumAdmin(admin.ModelAdmin):
    list_display = ['name', 'wedding', 'created_at']
    list_filter = ['wedding']
    search_fields = ['name', 'wedding__bride_name']


@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ['wedding', 'album', 'is_favourite', 'uploaded_at']
    list_filter = ['is_favourite', 'wedding', 'album']
    date_hierarchy = 'uploaded_at'


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ['title', 'wedding', 'category', 'duration_display', 'uploaded_at']
    list_filter = ['category', 'wedding']
    search_fields = ['title', 'wedding__bride_name']

# Register your models here.
