document.addEventListener('DOMContentLoaded', function() {
    const videoInput = document.querySelector('.video-input');
    const thumbnailContainer = document.getElementById('thumbnail-container');  // Просто получаем существующий контейнер

    function getYouTubeId(url) {
        if (!url) return null;
        const match = url.match(/(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/shorts\/)([a-zA-Z0-9_-]{11})/);
        return match ? match[1] : null;
    }

    videoInput.addEventListener('input', function() {
        const url = this.value.trim();
        const videoId = getYouTubeId(url);

        if (videoId) {
            // Вставляем обложку в существующий контейнер
            thumbnailContainer.innerHTML = `<img src="https://img.youtube.com/vi/${videoId}/maxresdefault.jpg"
                                                  onerror="this.src='https://img.youtube.com/vi/${videoId}/hqdefault.jpg'"
                                                  style="width: 100%; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.1);">`;
        } else if (url && !videoId) {
            // Вставляем заглушку в существующий контейнер
            thumbnailContainer.innerHTML = `<div style="background: #f8d7da; border: 1px solid #f5c6cb; border-radius: 12px; padding: 40px; text-align: center; color: #721c24;">
                                                🎬 Неверная ссылка YouTube
                                            </div>`;
        } else {
            // Очищаем контейнер
            thumbnailContainer.innerHTML = '';
        }
    });
});