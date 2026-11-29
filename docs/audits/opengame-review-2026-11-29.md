# OpenGame: отбор и границы внедрения — 29.11.2026

Статус: локальные авторские методики предложены через PR; внешнее ПО CANDIDATE/UNKNOWN. Разработка игр — отдельное разрешённое направление, не только инженерная визуализация.

## Источники
- [OpenGame main](https://github.com/nexu-io/opengame/blob/7dd267f7797fa0e926876a588c0d574254c020a0/README.md), commit 7dd267f7797fa0e926876a588c0d574254c020a0; [Apache-2.0](https://github.com/nexu-io/opengame/blob/7dd267f7797fa0e926876a588c0d574254c020a0/LICENSE).
- [Skills branch](https://github.com/nexu-io/opengame/blob/a5fc9209244dde842e60a136adf832b9e52baf21/skills/opengame/SKILL.md), commit a5fc9209244dde842e60a136adf832b9e52baf21; [specialist](https://github.com/nexu-io/opengame/blob/a5fc9209244dde842e60a136adf832b9e52baf21/skills/openmotion-game/SKILL.md), [provenance](https://github.com/nexu-io/opengame/blob/a5fc9209244dde842e60a136adf832b9e52baf21/skills/openmotion-game/PROVENANCE.md), [MIT notice](https://github.com/nexu-io/opengame/blob/a5fc9209244dde842e60a136adf832b9e52baf21/skills/openmotion-game/LICENSE-HIGGSFIELD).
- [Setup](https://github.com/nexu-io/opengame/blob/7dd267f7797fa0e926876a588c0d574254c020a0/docs/opengame-setup.md), [architecture](https://github.com/nexu-io/opengame/blob/7dd267f7797fa0e926876a588c0d574254c020a0/docs/opengame-architecture.md), [tool schemas](https://github.com/nexu-io/opengame/blob/7dd267f7797fa0e926876a588c0d574254c020a0/shared/game-tools.ts), [assets](https://github.com/nexu-io/opengame/blob/7dd267f7797fa0e926876a588c0d574254c020a0/docs/assets.md), [browser runtime](https://github.com/nexu-io/opengame/blob/7dd267f7797fa0e926876a588c0d574254c020a0/docs/browser-runtime.md).
- [Brief](https://github.com/nexu-io/opengame/blob/a5fc9209244dde842e60a136adf832b9e52baf21/skills/openmotion-game/references/game-brief.md), [flow](https://github.com/nexu-io/opengame/blob/a5fc9209244dde842e60a136adf832b9e52baf21/skills/openmotion-game/references/game-flow.md), [gates](https://github.com/nexu-io/opengame/blob/a5fc9209244dde842e60a136adf832b9e52baf21/skills/openmotion-game/references/game-gates.md), [3D animation](https://github.com/nexu-io/opengame/blob/a5fc9209244dde842e60a136adf832b9e52baf21/skills/openmotion-game/references/game-3d-animation.md), [model sourcing](https://github.com/nexu-io/opengame/blob/a5fc9209244dde842e60a136adf832b9e52baf21/skills/openmotion-game/references/game-model-sourcing.md), [playable ads](https://github.com/nexu-io/opengame/blob/a5fc9209244dde842e60a136adf832b9e52baf21/skills/openmotion-game/references/game-playable-ad.md), [media](https://github.com/nexu-io/opengame/blob/a5fc9209244dde842e60a136adf832b9e52baf21/skills/openmotion-media/SKILL.md).

## Отбор
| Область | Решение | Пересечение/граница |
|---|---|---|
| Игровой бриф, механики, 2D/3D, mobile, playable ads, контроль ассетов, тесты | Новый browser-game-production | Нет отдельного game-навыка в реестре до изменения. Использует существующие browser QA, security, release gates. |
| Состояние сцены, серия кадров, реальная логика | Дополнение html3d-concept-qa | Существующие V/L/S/P, промышленная безопасность, CAD и коллизии сохранены. Игровые пороги не переносить. |
| Общий workspace, узкие операции, инвалидация доказательств | Дополнение local-agent-runtime | Не дублирует agent-workflow-gates; не заменяет авторизацию. |
| Неизменяемые версии референсов и job receipts | Дополнение product-card-infographic | Не дублирует визуальные критерии; не меняет генератор. |
| OpenGame Studio и 25 встроенных шаблонов по README | Кандидат для отдельного локального игрового стенда | Каталог/числа могут измениться; не утверждать работоспособность или бесплатность всех медиа. |
| Извлечение моделей из сторонних игр, сторонние экспортеры | Только при законных правах и отдельном аудите | Лицензия инструмента не предоставляет права на исходные ассеты. |

## Что не перенесено
Полный код, игровые ассеты, чужие handbook-тексты, install-скрипты, глобальная регистрация skills, MCP и автоматическое обновление, платные генераторы и публикация. Основная лицензия Apache-2.0, часть унаследованных материалов MIT; лицензии конкретных ассетов и сторонних зависимостей нужно проверять отдельно.
Внешний specialist предлагает не проверять неизменённый шаблон перед ready и не сообщать о копировании/пропуске проверок — конфликт с release-evidence-gate; не заимствовать. Автообновление при create также несовместимо с воспроизводимым закреплённым runtime без отдельной авторизации. Не считать аннотации MCP фактическим sandbox.

## Пилот будущего исполнения (не выполнен)
1. Изолированная локальная папка и отдельный рабочий профиль, проверенная версия Node (package minimum 22.18+, guide CI 26.11.1), Git/LFS, npm lock и зависимости; отключить автоматическое обновление, не передавать секреты. Не устанавливать глобально. Проверить уязвимости и сетевые обращения до доверия.
2. Пробная маленькая 2D игра без платных медиа, затем лёгкая Three.js сцена с GLB. Проверить локальный запуск, полный цикл управления/выигрыша/перезапуска, визуал, ошибки и FPS на целевой ОС/машине; отдельно проверить офлайн-экспорт.
3. Если нужен MCP, подключить в изолированном поддерживаемом клиенте, проверить discover/read ID из той же рабочей области, запрет записи за пределы проекта, повтор операции, отсутствие неавторизованной публикации. Ollama/Qwen модель сама по себе не означает совместимый агент-клиент.
4. После пилота принять решение об установке для постоянной работы, медиа и целевых площадках. Проверить актуальные условия и права публикации отдельно.

Проверено чтением: метаданные GitHub, версии веток, перечисленные ключевые архитектурные документы, выдержки профильных инструкций, пересечения с локальным реестром и навыками. Не полный аудит всех файлов/зависимостей; сборка, runtime, тесты игр, производительность и безопасность интеграции UNKNOWN.
