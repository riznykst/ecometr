# EcoMetr — Hackathon Submission Checklist

Синхронизировано дословно из Google Drive «EcoMetr — Hackathon Submission Checklist» 2027-01-01, с исправлениями по аудиту P0 (`P0_AUDIT_2027-01-01.md`). Исправления помечены **[P0]**. Дедлайн: 10 января 2027, 23:59 PST. Репозиторий: https://github.com/riznykst/ecometr (приватный).

## Код и архитектура
* Двухслойный пайплайн ecometr_fa_pipeline.py загружен в папку проекта EcoMetr на Google Drive. **[P0] В Drive две копии: 17:11 без Gemini и 17:20 с Gemini; каноническая — 17:20, старая помечается архивной, не удаляется без подтверждения.**
* Числовые метрики Палмера и шкала качества 1–5 изолированы от LLM.
* Реализован audit_leaf_with_gemini (gemini-2.5-flash, GEMINI_RESPONSE_SCHEMA) с безопасным фолбэком при отсутствии ключа/SDK. **[P0] Фолбэк: `GEMINI_SKIPPED` без ключа/SDK, `GEMINI_ERROR` при ошибке вызова; расчёт не падает, но семантическая проверка не проводилась — `accepted` в этом случае не означает «прошёл оба слоя», исправление notes/статуса в плане кода.**
* Реализован evaluate_quality_gate (accepted / needs_review). **[P0] Калибровка >1.0% не блокирует подсчёт: метрики считаются, `status=REJECTED_CALIBRATION`, `record_status=needs_review`; 1.0% включительно проходит. `species_match=false`/`occlusion_risk=high` → needs_review, `medium` → accepted. Статусы: `OK`/`OK_DEMO`/`REJECTED_CALIBRATION`, `gemini_audit.status`: `OK`/`GEMINI_SKIPPED`/`GEMINI_ERROR`.**
* Проверить реальный запуск с установленным opencv-python (cv2) и google-genai на локальной машине/WSL. **[P0] Проверено 2027-01-01: в чистом venv `--demo` без ключа exit 0, `GEMINI_SKIPPED`, fa_integral=0.0321, grade 1; локальный агент подтвердил smoke PASS (issue #7). В системном Python cv2 нет, `requirements.txt` отсутствует — добавить.]**
* **[P0] Шаблон A4 не найден: сейчас 0.0% и accepted; планируемый отказ `TEMPLATE_NOT_FOUND` не реализован.**
* **[P0] Пороги шкалы 1–5: ≤0.055→1, ≤0.060→2, ≤0.065→3, ≤0.070→4, >0.070→5 (из кода QUALITY_GRADES).**
* **[P0] Схема: species_match boolean, occlusion_risk enum low/medium/high, damage_type string (enum только в промпте), field_advice string, confidence number (0–1 схемой не ограничен).**

## Демо и материалы
* Записать короткое видео-демо (фото на шаблоне A4 -> калибровка -> Gemini audit -> needs_review / accepted). **[P0] Не готово.]**
* Подготовить 2–3 реальных фото Acer platanoides (чистый лист, лист с отверстиями/некрозом, кадр с сильным наклоном/перекрытием). **[P0] Не готово; нужны также эталонные демо-JSON для 3 кейсов.]**
* Сверить описание в EcoMetr — План фичи и подготовки к хакатону с финальным текстом подачи. **[P0] Сверено аудитом; правки для Drive — в `DRIVE_DOCS_PATCH_2027-01-01.md`, Drive-документы без подтверждения не редактировались.]**
* Проверить дедлайн подачи (до 10 января 2027 г., 23:59 PST) и приложить ссылку на репозиторий/скрипт и демо-JSON. **[P0] Репозиторий: https://github.com/riznykst/ecometr; демо-JSON ещё нет.]**

## [P0] Недостающие артефакты
- [ ] `requirements.txt` (opencv-python, numpy, google-genai с версиями)
- [ ] 3 тестовых фото Acer platanoides + эталонные демо-JSON
- [ ] Видео-демо 60–90 с
- [ ] Печатный шаблон A4 (PDF/PNG)
- [ ] Манифест эталонного датасета (ревизия Методик 2011–2013)
