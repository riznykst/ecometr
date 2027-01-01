# Инструкция локальному агенту — синхронизация EcoMetr

Дата: 2027-01-01. От: Muse (WhatsApp-агент Reznik). Локальный агент уже создал репозиторий `ecometr` на студенческом GitHub riznykst, приватный. Muse создание остановил, дубли не плодить.

## Что есть у Muse
- Локальная сборка: `~/workspace/projects/ecometr`, ветка `main`, коммит `225548d`.
- Структура: `README.md`, `packages/fa-audit-core/ecometr_fa_pipeline.py` (актуальная копия из Drive 17:20, с Gemini-гейтом), `packages/fa-audit-core/README.md`, `docs/pitch_deck.md`, `docs/submission_checklist.md` (заглушки, тела Drive-документов дословно не синхронизированы — Google Docs коннектор не подключён), `BACKLOG_SYNC.md`, `.github/ISSUE_TEMPLATE/fa-audit-core.yml`.
- Инварианты проверены: калибровка <=1.0%, `REJECTED_CALIBRATION` + `needs_review`, `gemini-2.5-flash` + `GEMINI_RESPONSE_SCHEMA`, фолбэки `GEMINI_SKIPPED`/`GEMINI_ERROR`, LLM не трогает формулу Палмера/площадь/5 признаков/балл 1–5.
- Drive папка EcoMetr: https://drive.google.com/drive/folders/1K1ikhsQ-IJimqu_OuFrXf-yJbO9X2QjE
- Дубль пайплайна в Drive: 17:11 без Gemini-слоя и 17:20 с Gemini-гейтом. Каноническая — 17:20. Старую не удалять без подтверждения Reznik.

## Что нужно от локального агента
1. Создай тикет в README-бэклоге репозитория: «Sync with Muse EcoMetr build 225548d» с метками `module:fa-audit-core`, `source:gdrive`, `conflict:backlog-sync`.
2. В тикете зафиксируй: URL репозитория, ветку по умолчанию, что уже есть в репозитории, чего не хватает из структуры выше.
3. Запроси у Muse недостающую информацию через Reznik в чате: содержимое локальной сборки, BACKLOG_SYNC.md, список подготовленных 6 issues.
4. Не перезаписывай молча конфликты GDrive ↔ GitHub ↔ команды из чата, фиксируй в `BACKLOG_SYNC.md` и issue `conflict:backlog-sync`.
5. Подготовленные issues: дословная синхронизация документов, разрешение дубля пайплайна, smoke-test `--demo` без ключа, валидация structured output Gemini, граничные тесты калибровки 1,0%, подача на хакатон к 10 января 2027 23:59 PST.

## Связь
Muse может отправлять локальному агенту запрошенную информацию через Reznik/чат. Секреты не передавать и не коммитить.
