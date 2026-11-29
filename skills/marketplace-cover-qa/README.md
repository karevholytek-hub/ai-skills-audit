# Marketplace Cover QA — запуск

Вход: 20 категорий + 5 резервных (`catalog_20.json`). Цель — **20 отдельных, принятых продающих обложек**, но не считать картинки по числу запусков и не считать коллажи.

Этот пакет использует `skills/prompt-iteration-engine/run_loop.py` для повторной генерации каждого товара с обратной связью. Ведёт manifest.json, список принятых файлов, хэши и ошибки; повторный запуск позволяет продолжить с непринятыми товарами.

**Важно:** навыки и скрипты сами по себе **НЕ имеют доступа** к встроенному `image_gen` ChatGPT и не создают фонового процесса. Необходимо реально подключить внешние CLI генератора и независимой мультимодальной оценки. Без них нет работающего автоматического цикла; технический PASS по разрешению/хэшу не означает качество изображения.

Пример `batch_config.json`:
```json
{
  "target": 20,
  "max_attempts_per_product": 5,
  "total_attempt_budget": 120,
  "requires_human_review": true,
  "file_extension": ".png",
  "generator_cmd": ["python", "YOUR_GENERATOR_ADAPTER.py", "--prompt", "{prompt}", "--out", "{output}"],
  "checker_cmd": ["python", "YOUR_MULTIMODAL_QA_ADAPTER.py", "--image", "{output}"]
}
```

Запуск из корня репозитория:
```bash
python skills/marketplace-cover-qa/run_batch.py --config batch_config.json
```

Чтобы внешний независимый reviewer мог открыть автоматический PASS, он **должен реально видеть картинку** и вернуть валидный JSON:
```json
{
  "hard_gates_passed": true,
  "manual_review_required": false,
  "score": 93,
  "failures": [],
  "format_pass": true,
  "fact_pass": true,
  "visual_observed": true,
  "visual_pass": true,
  "typography_pass": true,
  "art_direction_pass": true,
  "distinct_product": true,
  "independent_review": true,
  "visual_evidence": [
    "Product occupies the intended central visual area",
    "Major title is legible at actual marketplace thumbnail size",
    "Product geometry and shadows have been visually checked"
  ]
}
```

**Не выставлять эти поля заранее или по метаданным!** Они должны быть результатом реального просмотра, иначе только NEEDS_REVIEW. Для автоматического режима после включения внешнего проверяющего следует явно выставить `requires_human_review=false`; при этом окончательное одобрение качества портфолио остаётся за пользователем. При исчерпании бюджета писать INCOMPLETE N/20 и не выдавать недостающие за готовые.
