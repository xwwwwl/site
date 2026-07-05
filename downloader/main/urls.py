from django.urls import path, include
from django.contrib.auth import views as auth_views
from . import views
urlpatterns = [
    path('', views.index, name='home'),
    path('download_page', views.download,name='download'),
    path('share_a_playlist', views.cut_music,name='cut_music'),
    path('signup', views.signup,name='signup'),
    path('login', auth_views.LoginView.as_view(
        template_name='main/login.html',
        next_page='home'  # После входа на главную
    ), name='login'),
    path('captcha/', include('captcha.urls')),
    path('download_video_1/', views.download_video_1, name='download_video_1'),
    path('play-track/<int:track_index>/', views.play_track, name='play_track'),



]
