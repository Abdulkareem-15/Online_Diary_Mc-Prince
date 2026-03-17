from django.urls import path
from . import views

app_name = 'gallery'

urlpatterns = [
    # Ukurasa wa nyumbani — wageni wanaona harusi zote
    path('', views.home, name='home'),

    # Harusi moja — wageni wanaona picha na video
    path('harusi/<int:pk>/', views.wedding_detail, name='wedding_detail'),

    # ---- MC Dashboard (zinahitaji login) ----
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/harusi/mpya/', views.wedding_create, name='wedding_create'),
    path('dashboard/harusi/<int:pk>/hariri/', views.wedding_edit, name='wedding_edit'),
    path('dashboard/harusi/<int:pk>/futa/', views.wedding_delete, name='wedding_delete'),
    path('dashboard/harusi/<int:pk>/simamia/', views.wedding_manage, name='wedding_manage'),

    # Kupakia picha na video
    path('dashboard/harusi/<int:wedding_pk>/picha/pakia/', views.upload_photos, name='upload_photos'),
    path('dashboard/harusi/<int:wedding_pk>/video/pakia/', views.upload_video, name='upload_video'),
    path('video/<int:pk>/futa/', views.video_delete, name='video_delete'),
    # Kufuta picha (AJAX)
    path('picha/<int:pk>/futa/', views.photo_delete, name='photo_delete'),
]
