# EcoMetr testdata — 3 кейса с эталонными JSON

Дата: 2027-01-01. Пайплайн: `packages/fa-audit-core/ecometr_fa_pipeline.py --image`, без GEMINI_API_KEY, поэтому `gemini_audit.status=GEMINI_SKIPPED`. Метрики Палмера не менялись.

## Происхождение

Поиск в Google Drive папках EcoMetr / Архив / Методики / Хакатон: реальных фото листьев на шаблоне A4 не найдено. Найдены схемы листа:
- `лист_клен_5_параметров_цветной.JPG`, Drive id `0B6UK57m8vKogalNBdTJyeEdOQ1U` — схема кленового листа с 5 параметрами, взята за основу.
- Схема берёзового листа, Drive id `0B-pmkf6zp171Y1gxVzUteGRQcDA` — не использовалась.
- Скриншот YouTube, Drive id `0B-pmkf6zp171em5Zd3hJVGJMUmcycGtWUnBkWWdGQ3JmSnpB` — не лист, не использовался.

Производные кейсы помечены `synthetic_derived` и не являются реальными фото.

## Кейсы

| Файл | Тип | JSON статус | fa_integral | grade |
|---|---|---|---|---|
| case1_clean_leaf.jpg | оригинал схемы из Drive | OK / accepted / GEMINI_SKIPPED | 0.0572 | 2 |
| case2_holes_necrosis_synthetic_derived.jpg | synthetic_derived: отверстия и некроз нарисованы | OK / accepted / GEMINI_SKIPPED | 0.0963 | 5 |
| case3_tilt_occlusion_synthetic_derived.jpg | synthetic_derived: поворот 25° и перекрытие | OK / accepted / GEMINI_SKIPPED | 0.2733 | 5 |

Ограничение: шаблон A4 на изображениях отсутствует, `calibration_error_pct=0.0`, поэтому `accepted` не означает полевую валидность. Для финала нужны реальные фото Acer platanoides на шаблоне A4.
