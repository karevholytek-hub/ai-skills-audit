# Внедрение полезных паттернов из AI curricula (27.11.2026)

CHANGE: закрыть пробелы в локальном поиске и выборе модели; KEEP: канонический skill-registry, governance, release gate, security, CRM-тексты, расчет КП и предметные QA. FAILURE: в базе был отбор курсов, но не исполняемый локальный retrieval/router. PROOF: 10 синтетических unit tests, readback Git blob SHA, проверка структуры PR и CI при доступности.

| Механизм | Что было | Что добавлено |
|---|---|---|
| Гибридный поиск | КП source cache, исторические источники и evidence-first-research | SQLite FTS5/BM25, cosine/RRF на переданных векторах, exact ID, provenance, изоляция экземпляра |
| Выбор модели | список кандидатов PR #49, governance с метриками | select_model: проверенные профили, ограничения RAM/VRAM/контекста/capability/class, local-first, deny cloud по умолчанию |
| Контекст и память | START-HERE, skill-registry, governance, daily-sync, checkpoint | профильная инструкция по типам памяти и привязке к scope/версии; не второй маршрутизатор |
| CRM/MCP | project-security-audit, bitrix-crm-comments | профильный порядок typed tools, cursor, readback и тестовые сценарии; реальный адаптер пока отсутствует |
| QA, безопасность | release-evidence-gate, agent-harness-audit, prompt-iteration-engine | повторное использование, конкретные критерии для retrieval/model runtime; не новый gate |
| Разработка, обучение, IoT/Java/Azure | профильные правила | справочные источники из PR #51; лишний стек не устанавливать |

Локально выполнено python -m unittest discover -s tests -p test_local_agent_core.py -v: 10/10 OK. SHA тестированных Git blobs: scripts/local_agent_core.py 3bc3c5a1fd4211aef9df257fb59eb26da2f45f0d; tests/test_local_agent_core.py f3740776562cba02c66de9edebea249fb7e8437c. Среда Linux/Python; синтетические векторы, не измерение качества embeddings. Ни CRM, ни облако, ни физические компьютеры не затронуты. Модельные профили не заполнены выдуманными измерениями. Интеграции, постоянный индекс, масштабирование, реальный RAG, загрузчик XLSX/PDF и n8n — UNKNOWN, требуют отдельного исполнения в целевой среде. Не выдавать за готового автономного агента.

Источники: PR #51 и ссылки в local-agent-runtime. Решения по криптографическим квитанциям, многомодельному исполнению и отдельному memory framework отложены до доказанной потребности; не вводить новые зависимости ради учебного примера.
