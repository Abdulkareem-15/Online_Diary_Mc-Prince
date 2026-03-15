from django import forms
from .models import Wedding, Album, Photo, Video


class WeddingForm(forms.ModelForm):
    class Meta:
        model = Wedding
        fields = ['bride_name', 'groom_name', 'wedding_date', 'location',
                  'description', 'cover_image', 'is_public']
        widgets = {
            'wedding_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }
        labels = {
            'bride_name': 'Jina la Bibi',
            'groom_name': 'Jina la Bwana',
            'wedding_date': 'Tarehe ya Harusi',
            'location': 'Mahali',
            'description': 'Maelezo',
            'cover_image': 'Picha ya Jalada',
            'is_public': 'Inaonekana kwa wageni',
        }


class AlbumForm(forms.ModelForm):
    class Meta:
        model = Album
        fields = ['name', 'description']
        labels = {
            'name': 'Jina la Album',
            'description': 'Maelezo',
        }


class PhotoUploadForm(forms.Form):
    # Form ya kawaida — si ModelForm
    album = forms.ModelChoiceField(
        queryset=Album.objects.none(),  # tutajaza kwenye view
        required=False,
        label='Album'
    )
    caption = forms.CharField(
        max_length=255,
        required=False,
        label='Maelezo mafupi'
    )
    is_favourite = forms.BooleanField(
        required=False,
        label='Picha bora'
    )

    class Meta:
        model = Photo
        fields = ['images', 'album', 'caption', 'is_favourite']
        labels = {
            'caption': 'Maelezo mafupi',
            'is_favourite': 'Picha bora',
        }


class VideoUploadForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = ['title', 'video_file', 'thumbnail', 'category']
        labels = {
            'title': 'Kichwa cha Video',
            'video_file': 'Faili la Video',
            'thumbnail': 'Picha ya Video (hiari)',
            'category': 'Aina ya Video',
        }
