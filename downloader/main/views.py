from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.views.decorators.cache import never_cache
from .forms import SingUpForm
from .utils import extract_youtube_id, download_youtube_audio, split_audio_by_silence_librosa
from django.shortcuts import render
from django.http import JsonResponse, FileResponse, HttpResponse
import os
import tempfile
from django.conf import settings
import zipfile
import threading
import time


def delayed_cleanup_files(file_paths, delay_seconds=600):
    def cleanup():
        time.sleep(delay_seconds)
        for file_path in file_paths:
            try:
                if os.path.exists(file_path):
                    os.unlink(file_path)
                    print(f"Deleted: {file_path}")
            except Exception as e:
                print(f"Error deleting {file_path}: {e}")

    thread = threading.Thread(target=cleanup, daemon=True)
    thread.start()


@never_cache
def signup(request):
    if request.method == 'POST':
        form = SingUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = SingUpForm()

    return render(request, 'main/signup.html', {'form': form})


def index(request):
    thumbnail_url = ''
    info = ''
    if request.method == 'POST':

        video_url = request.POST.get('video_url', '')
        if video_url:
            id = extract_youtube_id(video_url)
            if id:
                thumbnail_url = f'https://img.youtube.com/vi/{id}/maxresdefault.jpg'
            else:
                thumbnail_url = '/static/main/img/default-video-thumbnail.png'

        else:
            info = "Пожалуйста, введите ссылку"
            thumbnail_url = ''

    return render(request, 'main/index.html', {'info': info, 'thumbnail_url': thumbnail_url})


def download(request):
    context = {}

    if request.method == 'POST':

        video_url = request.POST.get('video_url', '')
        context['text'] = video_url
        id = extract_youtube_id(video_url)
        if id:

            request.session['id'] = f'https://img.youtube.com/vi/{id}/maxresdefault.jpg'
            request.session['url'] = video_url
            request.session['format'] = request.POST.get('format', 'mp3')
            return redirect('download_video_1')

        else:
            context['error'] = "некорректная ссылка"

    return render(request, 'main/download.html', context)


def download_video_1(request):
    context = {}
    context['id'] = request.session.get('id')
    context['text'] = request.session.get('url')
    format = request.session.get('format')
    video_url = request.session.get('url')
    result = download_youtube_audio(video_url, format)
    if request.method == 'POST':
        if result["success"]:
            filepath = result['filepath']
            filename = result['filename']
            if format == 'mp4':
                content_type = 'video/mp4'
            else:
                content_type = 'audio/mpeg'

            response = FileResponse(
                open(filepath, 'rb'),
                content_type=content_type,
                as_attachment=True,
                filename=filename
            )

            response._resource_closers.append(lambda: os.remove(filepath))

            return response
        else:
            context['error'] = result.get('error', 'Произошла ошибка при скачивании')
            context['download'] = False
    return render(request, 'main/download.html', context)


def play_track(request, track_index):
    saved_tracks = request.session.get('saved_tracks', [])

    if 0 <= track_index < len(saved_tracks):
        track_path = saved_tracks[track_index]
        if os.path.exists(track_path):
            # Определяем MIME тип по расширению
            if track_path.endswith('.wav'):
                content_type = 'audio/wav'
            elif track_path.endswith('.mp3'):
                content_type = 'audio/mpeg'
            else:
                content_type = 'audio/mpeg'

            response = FileResponse(
                open(track_path, 'rb'),
                content_type=content_type,
                as_attachment=False  # Важно: False для прослушивания, а не скачивания
            )
            # Добавляем заголовки для кэширования
            response['Cache-Control'] = 'no-cache'
            response['Accept-Ranges'] = 'bytes'
            return response

    return HttpResponse('Track not found', status=404)


def cut_music(request):
    context = {}
    selected_indices = request.POST.getlist('selected_tracks')
    tracks_to_download = request.session.get('saved_tracks', [])

    if selected_indices and tracks_to_download:
        # Собираем ВСЕ файлы для удаления
        all_files_to_delete = []

        # Добавляем все треки
        if 'saved_tracks' in request.session:
            all_files_to_delete.extend(request.session['saved_tracks'])

        # Добавляем исходный файл
        if 'input_temp_file' in request.session:
            all_files_to_delete.append(request.session['input_temp_file'])
        delayed_cleanup_files(all_files_to_delete, delay_seconds=600)

    if 'selected_tracks' in request.POST:

            # Создаем ZIP с выбранными треками
            zip_buffer = tempfile.NamedTemporaryFile(delete=False, suffix='.zip')
            with zipfile.ZipFile(zip_buffer, 'w') as zipf:
                for idx in selected_indices:
                    idx = int(idx)
                    if idx < len(tracks_to_download):
                        track_path = tracks_to_download[idx]
                        if os.path.exists(track_path):
                            zipf.write(track_path, os.path.basename(track_path))

            # Добавляем ZIP файл в список на удаление\
            all_files_to_delete = []
            all_files_to_delete.append(zip_buffer.name)
            delayed_cleanup_files(all_files_to_delete, delay_seconds=600)
            # Запускаем отложенное удаление ВСЕХ файлов через 10 минут
              # 600 секунд = 10 минут

            # Очищаем сессию
            if 'saved_tracks' in request.session:
                del request.session['saved_tracks']
            if 'input_temp_file' in request.session:
                del request.session['input_temp_file']

            # Отправляем файл
            response = FileResponse(
                open(zip_buffer.name, 'rb'),
                content_type='application/zip',
                as_attachment=True,
                filename='selected_tracks.zip'
            )
            return response

    if request.method == 'POST':
        if request.FILES:
            min_silence_duration = float(request.POST.get('min_silence_duration', 0.4))
            min_track_duration = float(request.POST.get('min_track_duration', 30))
            keep_silence = float(request.POST.get('keep_silence', 1))
            audio_file = request.FILES.get('file')

            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_file:
                for chunk in audio_file.chunks():
                    tmp_file.write(chunk)
                tmp_path = tmp_file.name

            output_folder = settings.TEMP_AUDIO_DIR
            try:
                # Обрабатываем файл
                saved_tracks = split_audio_by_silence_librosa(
                    tmp_path,
                    output_folder,
                    min_silence_duration,
                    min_track_duration,
                    keep_silence
                )

                if saved_tracks:
                    # Сохраняем список треков в сессии
                    request.session['saved_tracks'] = saved_tracks
                    request.session['input_temp_file'] = tmp_path

                    # Получаем информацию о треках для отображения
                    tracks_info = []
                    for i, track_path in enumerate(saved_tracks, 1):
                        # Получаем длительность трека
                        import librosa
                        duration = librosa.get_duration(filename=track_path)
                        tracks_info.append({
                            'id': i - 1,  # индекс для выбора
                            'number': i,
                            'name': os.path.basename(track_path),
                            'duration': f"{int(duration) // 60} мин {int(duration) % 60} сек",
                            'size': f"{os.path.getsize(track_path) / 1024 / 1024:.1f} МБ"
                        })

                    context['tracks'] = tracks_info
                    context['show_selection'] = True
                else:
                    context['error'] = 'Не удалось создать треки'
                    # Очищаем при ошибке
                    if os.path.exists(tmp_path):
                        os.unlink(tmp_path)

            except Exception as e:
                context['error'] = f'Ошибка обработки: {str(e)}'
                # Очищаем при ошибке
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)

        else:
            context['error'] = 'нет файла'

    return render(request, 'main/cut_music.html', context)