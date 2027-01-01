# Правки Drive-документов EcoMetr по аудиту P0 — 2027-01-01

Статус: подготовлено, **Drive-документы не редактировались** — применять после подтверждения Reznik. Код не трогался, метрики Палмера не менялись. Источник: `P0_AUDIT_2027-01-01.md`.

## «EcoMetr — План фичи и подготовки к хакатону»

1. Раздел 2, «Контроль качества снимка»: заменить
   > Автоматическая блокировка подсчёта, если погрешность по калибровочному маркеру превышает 1%.
   на
   > При погрешности калибровки > 1.0% метрики считаются, но запись помечается `status=REJECTED_CALIBRATION`, `record_status=needs_review` и не попадает на карту как принятая. Ровно 1.0% проходит. `calibration_error_pct` — отклонение соотношения сторон найденного четырёхугольника от A4.
2. Раздел 2, признаки: после «5 ключевых парных признаков» добавить «(аппроксимация ширин маски на 5 уровнях высоты листа 20/35/50/65/80%, по аналогии с исторической схемой)».
3. Раздел 5.1: заменить «Текущая версия ecometr_fa_pipeline.py использует только классический CV… в архитектуру добавляется слой Gemini API» на «Gemini-слой реализован (gemini-2.5-flash, GEMINI_RESPONSE_SCHEMA, фолбэки GEMINI_SKIPPED/GEMINI_ERROR); каноническая копия пайплайна в Drive — 17:20, копия 17:11 архивная».
4. Раздел 5.2 п.2: добавить честные статусы: `status` OK/OK_DEMO/REJECTED_CALIBRATION; `record_status` accepted/needs_review; `gemini_audit.status` OK/GEMINI_SKIPPED/GEMINI_ERROR. При GEMINI_SKIPPED/ERROR семантическая проверка не проводилась, accepted не означает прохождение обоих слоёв. `species_match=false`/`occlusion_risk=high` → needs_review, `medium` → accepted. Шаблон A4 не найден: сейчас 0.0%/accepted, планируемый отказ TEMPLATE_NOT_FOUND не реализован.
5. Раздел 5.3: уточнить схему — occlusion_risk enum low/medium/high; damage_type string, список none/necrosis/pests/mechanical/mixed только в промпте; confidence number, диапазон 0–1 схемой не ограничен; фолбэк species_match=null, occlusion_risk=unknown, damage_type=not_evaluated/error.
6. Добавить пороги шкалы 1–5: ≤0.055→1 Чисто (норма); ≤0.060→2; ≤0.065→3; ≤0.070→4; >0.070→5, с указанием источника.
7. Раздел 5.4 п.1: заменить «Добавить модуль Gemini» на «Добавить requirements.txt; исправить notes/статус при GEMINI_SKIPPED/ERROR; реализовать TEMPLATE_NOT_FOUND».

## «EcoMetr — Hackathon Submission Checklist»

1. «Пайплайн загружен в папку» → «В Drive две копии (17:11 без Gemini, 17:20 каноническая с Gemini), старая архивная».
2. Добавить ссылку репозитория https://github.com/riznykst/ecometr (приватный).
3. Пункт запуска отметить выполненным 2027-01-01 (venv + локальный smoke PASS issue #7, GEMINI_SKIPPED, fa_integral=0.0321), с пометкой: requirements.txt отсутствует.
4. Добавить недостающие артефакты: requirements.txt, 3 фото + эталонные демо-JSON, видео-демо, печатный шаблон A4, манифест датасета.
5. Добавить честные статусы и пороги шкалы из пп. 4–6 плана выше.
