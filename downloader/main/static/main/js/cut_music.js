// аккордеон для точной настройки
const toggle = document.getElementById('accordionToggle');
const content = document.getElementById('accordionContent');
const icon = document.getElementById('accordionIcon');

if (toggle && content && icon) {
    toggle.addEventListener('click', () => {
        content.classList.toggle('show');
        icon.classList.toggle('open');
    });
}

// ползунки
const startSlider = document.getElementById('startSlider');
const endSlider = document.getElementById('endSlider');
const qualitySlider = document.getElementById('qualitySlider');
const startValue = document.getElementById('startValue');
const endValue = document.getElementById('endValue');
const qualityValue = document.getElementById('qualityValue');

if (startSlider && endSlider && qualitySlider) {
    startSlider.addEventListener('input', function() {
        startValue.textContent = this.value;
    });

    endSlider.addEventListener('input', function() {
        endValue.textContent = this.value;
    });

    qualitySlider.addEventListener('input', function() {
        qualityValue.textContent = this.value;
    });
}

// Сброс настроек по умолчанию
const defaultSettings = {
    startSlider: 0.4,    // минимальная продолжительность молчания
    endSlider: 30,       // минимальная продолжительность трека
    qualitySlider: 1     // продолжительность тишины
};

const resetButton = document.querySelector('.btn-defoult-settings');

if (resetButton) {
    resetButton.addEventListener('click', () => {
        // Сбрасываем ползунки
        startSlider.value = defaultSettings.startSlider;
        endSlider.value = defaultSettings.endSlider;
        qualitySlider.value = defaultSettings.qualitySlider;

        // Обновляем отображаемые значения
        startValue.textContent = defaultSettings.startSlider;
        endValue.textContent = defaultSettings.endSlider;
        qualityValue.textContent = defaultSettings.qualitySlider;

        // Подсветить кнопку при сбросе
        resetButton.style.transform = 'scale(0.95)';
        setTimeout(() => {
            resetButton.style.transform = '';
        }, 200);
    });
}

