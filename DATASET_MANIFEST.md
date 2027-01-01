# EcoMetr — Dataset Manifest

Дата: 2027-01-01. Статус: честный реестр происхождения; ревизии архива не выдумываются — где ревизия не проверена, так и указано.

## 1. Источники в Google Drive

Папка EcoMetr: id `1K1ikhsQ-IJimqu_OuFrXf-yJbO9X2QjE`,
https://drive.google.com/drive/folders/1K1ikhsQ-IJimqu_OuFrXf-yJbO9X2QjE
Подпапки: Хакатон, Архив, Методики. Исторические файлы не удаляются.

Известные файлы (проверено 2027-01-01):
- «EcoMetr — План фичи и подготовки к хакатону», doc id `1KuJLDY6yJEadkfsE5BRzj_cat4O9CGWFdG80W5RunHc`
- «EcoMetr — Demo Pitch Deck (Gemini Hackathon)», doc id `1n6Cs-w0iipHcu-KM8hOvbMd8Af7jU2YGJWyXr6H-2PA`
- «EcoMetr — Hackathon Submission Checklist», doc id `1n9knU3vEDCc8G8VjSD-kGYLb28fHeEa5J-DBgPC6X7o`
- «EcoMetr — Backlog заданий для агентов», doc id `15HRmSYF831TCyx1N4Gy423ezK4QRTR0s3-Y1KDMyyRw`
- `ecometr_fa_pipeline.py` каноническая, id `1fTxs7LWyABPpy8SM8LJub6qJ8Sw6_IFW` (с Gemini-гейтом)
- `ecometr_fa_pipeline.py` дубликат без Gemini-слоя, id `1LbkT6xXrS215nQOMCxmlwpgViNlyBn4V` — история, не удалять без подтверждения

Карта Acer:
- «Київ: динаміка ФА листків ACER PLATANOIDES L.», map id `1esF3dEQDl5jDIl1_GCRTwKxRNQw`
- Копия карты, id `1mVrTcKC9LWcoevS49mo_B3YwvWE`

Схема листа, основа testdata:
- `лист_клен_5_параметров_цветной.JPG`, Drive id `0B6UK57m8vKogalNBdTJyeEdOQ1U`

Исторический архив 2011–2013: упомянут в бэклоге (P1 #4 исторические данные/датасет).
Ревизия архива, состав файлов и полнота НЕ проверены на 2027-01-01 — требуется отдельная ревизия, здесь не утверждается ничего сверх этого.

## 2. Testdata (локально, ~/workspace/projects/ecometr/testdata/)

Пайплайн `packages/fa-audit-core/ecometr_fa_pipeline.py --image`, без GEMINI_API_KEY, `GEMINI_SKIPPED`. Метрики Палмера не менялись.

| Файл | Происхождение | fa_integral | grade |
|---|---|---|---|
| case1_clean_leaf.jpg | оригинал схемы из Drive | 0.0572 | 2 |
| case2_holes_necrosis_synthetic_derived.jpg | synthetic_derived: отверстия/некроз нарисованы | 0.0963 | 5 |
| case3_tilt_occlusion_synthetic_derived.jpg | synthetic_derived: поворот/перекрытие | 0.2733 | 5 |
| case1_clean_on_a4_composite_derived.jpg | composite_derived: схема на A4 ArUco | 0.0429 | 1 |
| case2_holes_necrosis_on_a4_composite_derived.jpg | composite_derived | 0.0432 | 1 |
| case3_tilt_on_a4_composite_derived.jpg | composite_derived | 0.27 | 5 |

Каждый кейс имеет парный эталонный JSON с тем же именем.

## 3. A4 шаблон

- `testdata/A4_Calibration_Sheet_ArUco_DICT_4X4_50.pdf` — сгенерирован 2027-01-01, настоящие ArUco DICT_4X4_50, маркеры 30 мм ID 0–3, A4 210×297 мм, печать в 100%.
- `testdata/a4_calibration_template_reference.jpg` — референсная картинка от Reznik; на ней чёрные квадраты, не настоящие маркеры, для печати не годится.
- Ссылка на PDF в корневом README репозитория riznykst/ecometr.

## 4. Что реально, что производное

Реально:
- Схема кленового листа из Drive и её JSON-прогон (case1).
- Карта Acer и документы EcoMetr в Drive.
- A4 PDF с настоящими маркерами (детектятся OpenCV).

Производное (не полевые данные):
- synthetic_derived кейсы 2–3 без A4.
- composite_derived кейсы 1–3 на A4: схема программно помещена на шаблон.
- `accepted` при calibration_error_pct=0.0 не означает полевую валидность.

## 5. Пробелы

- Реальных фото Acer platanoides на распечатанном A4 нет — нужны для финала.
- Ревизия исторического архива 2011–2013 не проведена: состав, годы, точки, полнота неизвестны.
- Живой Gemini round-trip не проверен (нужен ключ через безопасный маршрут).
- Видео-демо 60–90 с отсутствует.
- Подача хакатона до 2027-01-10 23:59 PST.
