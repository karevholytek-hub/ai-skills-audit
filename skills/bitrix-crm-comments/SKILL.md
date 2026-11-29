---
name: bitrix-crm-comments
description: >-
  Use when writing or updating Bitrix24 CRM timeline comments or open todos from
  email/call notes for sales leads and deals.
---
# Bitrix CRM comments and todos

## Tone (hard rule)
- Пиши как пользователь с телефона: по факту, по-русски. Не как бот, не как отчёт руководству, не как аудит.
- **Понятность постороннему:** текст должен быть понятен коллеге без твоего контекста — кто клиент/контакт, о чём договорились, что дальше. Не сжимать до намёков («по NDA», «линия стояла») без расшифровки. Короче ≠ загадка.
- Перед сохранением: если по фразе можно подумать, что писал ИИ — **не сохранять**, переписать.
- Тема дела: обычная рабочая (`Связаться с клиентом` и т.п.). **Запрещены** темы-отчёты: «Контроль реакции…», «Ожидание ОС…», «Follow-up по КП…».
- В деле/комментарии **не тащить** почту, телефон, id, «пакет … руб. (почта …)» и прочий мусор, если пользователь сам это не продиктовал.
- Запрещены канцелярит и ярлыки: «контроль реакции», «ожидаю обратной связи», «вводные:», «суть:», «итог:», чеклисты «Выяснить: бюджет/тендер/ЛПР…» (кроме дословного текста от пользователя).
- Запрещены статусные бот-строки: «письмо непрочитано», «без реакции N дней», кто/какой бот обработал письмо, REST/method-болтовня.
- Одна-две датированные строки (DD.MM), сверху новее. Без длинного тире, без «красивых» списков.

## Дела — только активные
- Дело = действие пользователя или команды, не пассивное ожидание.
- **Нельзя:** «ждать материалы», «дождаться ответа», «ожидать ТЗ».
- **Нужно:** «напомнить про ТЗ», «запросить материалы», «проконтролировать получение чертежей», «перезвонить», «переговорить с …».
- В описании дела кратко: зачем звонить/писать и что спросить.

## Incoming email with **new project input** (ТЗ, drawings, specs, new requirements)
1. Prefer updating an existing pinned project-input comment on that lead/deal; do not create a duplicate.
2. Comment must include the email attachments (readable filenames) and must be pinned.
3. Body: brief context + **verbatim quotes** of the customer’s important remarks from the letter. Do not drop customer comments that change the task.
4. Filenames before upload: readable Cyrillic/Latin, spaces→`_`, keep extension, no mojibake, fix typos, replace `IMG`+timestamp with meaning.

## Attachments (hard rule — verify after every upload/update)
- Upload via `FILES: [["readable_name.ext", "<base64>"], …]` only.
- **Never** pass bare numeric disk/file ids in `FILES` on `crm.timeline.comment.update` — Bitrix replaces real files with ~5-byte hash-named junk.
- After add/update, immediately `crm.timeline.comment.get` and check **each** attachment:
  - name: human-readable, has real extension, not a 32-char hash, no mojibake;
  - size: >1 KB and equals the source file size;
  - type/format matches the extension (image/pdf/cad etc.).
- If any check fails: treat as broken, remove/replace, re-upload from source (mail/archive), verify again. Do not leave broken files on the comment.
- When updating comment text only and files must stay: re-upload the same source bytes with correct names (do not “preserve” by id list).

## Routine email (acks, КП requests without new drawings, short replies)
- Do **not** add a timeline comment.
- Update the **current open todo** on the lead/deal (ASSIGNED_BY_ID of the owner): **prepend** one dated line with the essence of the letter (newest on top).
- Move deadline to today or tomorrow so it is never left overdue.
- Create a new todo only if there is no open one.

## Deal field «Комментарии по сделке» ([идентификатор настраиваемого поля исключён])
- After each touch on a **deal**: prepend a dated line with the current situation (same human tone as above).

## Scope
- Only entities assigned to the sales owner the user named for the workflow.
- If no matching lead/deal: say so and write nothing in CRM.
