from django.shortcuts import render
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q

from .models import Wedding, Album, Photo, Video
from .forms import WeddingForm, VideoUploadForm, AlbumForm

# ============================================================
# UKURASA WA NYUMBANI — wageni wanaona harusi zote za MC
# ============================================================
def home(request):
    weddings = Wedding.objects.filter(is_public=True).order_by('-wedding_date')

    # Utafutaji
    query = request.GET.get('q', '')
    if query:
        weddings = weddings.filter(
            Q(bride_name__icontains=query) |
            Q(groom_name__icontains=query) |
            Q(location__icontains=query)
        )

    # Paginator — harusi 12 kwa ukurasa
    paginator = Paginator(weddings, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'gallery/home.html', {
        'page_obj': page_obj,
        'query': query,
    })


# ============================================================
# UKURASA WA HARUSI MOJA — picha na video zake zote
# ============================================================
def wedding_detail(request, pk):
    wedding = get_object_or_404(Wedding, pk=pk, is_public=True)
    albums = wedding.albums.prefetch_related('photos')
    videos = wedding.videos.all()
    photos_no_album = wedding.photos.filter(album=None)

    return render(request, 'gallery/wedding_detail.html', {
        'wedding': wedding,
        'albums': albums,
        'videos': videos,
        'photos_no_album': photos_no_album,
    })


# ============================================================
# DASHBOARD YA MC — inayohitaji login
# ============================================================
@login_required
def dashboard(request):
    weddings = Wedding.objects.filter(mc=request.user).order_by('-wedding_date')

    # Takwimu fupi
    total_weddings = weddings.count()
    total_photos = Photo.objects.filter(wedding__mc=request.user).count()
    total_videos = Video.objects.filter(wedding__mc=request.user).count()

    return render(request, 'gallery/dashboard.html', {
        'weddings': weddings,
        'total_weddings': total_weddings,
        'total_photos': total_photos,
        'total_videos': total_videos,
    })


# ============================================================
# ONGEZA HARUSI MPYA
# ============================================================
@login_required
def wedding_create(request):
    if request.method == 'POST':
        form = WeddingForm(request.POST, request.FILES)
        if form.is_valid():
            wedding = form.save(commit=False)
            wedding.mc = request.user
            wedding.save()
            messages.success(request, f'Harusi ya {wedding} imeongezwa!')
            return redirect('gallery:dashboard')
    else:
        form = WeddingForm()

    return render(request, 'gallery/wedding_form.html', {'form': form})


# ============================================================
# HARIRI HARUSI
# ============================================================
@login_required
def wedding_edit(request, pk):
    wedding = get_object_or_404(Wedding, pk=pk, mc=request.user)

    if request.method == 'POST':
        form = WeddingForm(request.POST, request.FILES, instance=wedding)
        if form.is_valid():
            form.save()
            messages.success(request, 'Harusi imesasishwa!')
            return redirect('gallery:dashboard')
    else:
        form = WeddingForm(instance=wedding)

    return render(request, 'gallery/wedding_form.html', {
        'form': form,
        'wedding': wedding,
    })


# ============================================================
# FUTA HARUSI
# ============================================================
@login_required
def wedding_delete(request, pk):
    wedding = get_object_or_404(Wedding, pk=pk, mc=request.user)
    if request.method == 'POST':
        jina = str(wedding)
        wedding.delete()
        messages.success(request, f'Harusi ya {jina} imefutwa.')
        return redirect('gallery:dashboard')

    return render(request, 'gallery/wedding_confirm_delete.html', {
        'wedding': wedding
    })


# ============================================================
# PAKIA PICHA — inaweza kupakia nyingi kwa wakati mmoja
# ============================================================
@login_required
def upload_photos(request, wedding_pk):
    wedding = get_object_or_404(Wedding, pk=wedding_pk, mc=request.user)

    if request.method == 'POST':
        files = request.FILES.getlist('images')  # picha nyingi kwa pamoja
        album_id = request.POST.get('album')
        album = None

        if album_id:
            album = get_object_or_404(Album, pk=album_id, wedding=wedding)

        count = 0
        for f in files:
            # Angalia aina ya faili
            if f.content_type not in ['image/jpeg', 'image/png', 'image/webp']:
                messages.warning(request, f'{f.name} — aina hii ya faili hairuhusiwi.')
                continue

            # Angalia ukubwa (max 50MB)
            if f.size > 50 * 1024 * 1024:
                messages.warning(request, f'{f.name} ni kubwa sana (max 50MB).')
                continue

            Photo.objects.create(
                wedding=wedding,
                album=album,
                image=f,
            )
            count += 1

        if count:
            messages.success(request, f'Picha {count} zimepakiwa!')
        return redirect('gallery:wedding_manage', pk=wedding.pk)

    albums = wedding.albums.all()
    return render(request, 'gallery/upload_photos.html', {
        'wedding': wedding,
        'albums': albums,
    })


# ============================================================
# PAKIA VIDEO
# ============================================================
@login_required
def upload_video(request, wedding_pk):
    wedding = get_object_or_404(Wedding, pk=wedding_pk, mc=request.user)

    if request.method == 'POST':
        form = VideoUploadForm(request.POST, request.FILES)
        if form.is_valid():
            video = form.save(commit=False)
            video.wedding = wedding

            # Angalia ukubwa (max 500MB)
            if request.FILES['video_file'].size > 500 * 1024 * 1024:
                messages.error(request, 'Video ni kubwa sana (max 500MB).')
                return render(request, 'gallery/upload_video.html', {
                    'form': form, 'wedding': wedding
                })

            video.save()
            messages.success(request, f'Video "{video.title}" imepakiwa!')
            return redirect('gallery:wedding_manage', pk=wedding.pk)
    else:
        form = VideoUploadForm()

    return render(request, 'gallery/upload_video.html', {
        'form': form,
        'wedding': wedding,
    })

# ============================================================
# SIMAMIA HARUSI — MC anaona picha zake zote
# ============================================================
@login_required
def wedding_manage(request, pk):
    wedding = get_object_or_404(Wedding, pk=pk, mc=request.user)
    photos = wedding.photos.select_related('album').order_by('-uploaded_at')
    videos = wedding.videos.order_by('-uploaded_at')
    albums = wedding.albums.all()

    return render(request, 'gallery/wedding_manage.html', {
        'wedding': wedding,
        'photos': photos,
        'videos': videos,
        'albums': albums,
    })


# ============================================================
# FUTA PICHA NA VIDEO (AJAX)
# ============================================================
@login_required
def photo_delete(request, pk):
    photo = get_object_or_404(Photo, pk=pk, wedding__mc=request.user)
    if request.method == 'POST':
        photo.delete()
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'status': 'error'}, status=400)

@login_required
def video_delete(request, pk):
    video = get_object_or_404(Video, pk=pk, wedding__mc=request.user)
    if request.method == 'POST':
        video.delete()
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'status': 'error'}, status=400)

# Create your views here.
