# Сценарии выбора - не загружать всё сразу

Локальный источник всегда впереди. В колонке 2 присутствуют уже активные **локально адаптированные инструкции**, а в колонке 3 - всё ещё непроверенные внешние кандидаты. Внешние инструменты и программы не установлены автоматически.

| Задача | Свои навыки / репозиторий | Кандидаты из priority-shortlist | Обязательная проверка |
|---|---|---|---|
| KUKA.Sim роботизированная сварочная ячейка | kuka-sim-native-cell, welding-knowledge-base, html-robocell-*, cad-deterministic-validator, parametric-geometry-guardrails | cad-file-interop, assemblies-and-mates, tolerance-gdt-review | Родные компоненты KUKA, открытие модели, коллизии и безопасность; визуал не сертификат |
| STEP-Lite, КОМПАС и CAD-конвертация | cad-format-fidelity, cad-dims, software-release-acceptance, cad-brep-mesh-health, freecad-headless-workflow | freecad-power-user, brep-topology-review, cad-validator-designer, mesh-quality-review | Единицы, B-Rep, цвета, дерево сборки, точность после round-trip |
| Windows PDF viewer или другое настольное приложение | software-release-acceptance, windows-winui-validation, release-evidence-gate, bug-root-cause-debugging | winui-app, find-bugs, systematic-debugging, verification-before-completion | EXE, запуск на целевой ОС, печать и ассоциации, поведение окон |
| Морской сайт, анимация одуванчика, параллакс | visual-acceptance-gate, wow-art-direction-gate, webgl-water-motion-qa, web-animation-performance-loop, browser-journey-qa + код сайта | web-design-guidelines, 3d-underwater-god-rays, 3d-ultra-realistic-water, optimize-web-animations, react-best-practices | Движение на мобильных, лёгкость загрузки, честный fps, отсутствие наслоений |
| Портфолио, упаковка, инфографика, бренд | design-portfolio-selection, visual-acceptance-gate, design-evidence-critique, visual-concept-production, photorealism-qa по ситуации | canvas-design, brand-guidelines, frontend-design, creative-director | Оценивать **каждый объект отдельно**, типографика, качество мокапа и печати |
| Ювелирные изделия | PR #9 jewelry-design-qa после допуска + визуальный gate | canvas-design, brand-guidelines, tolerance-gdt-review только для корректной инженерной применимости | Пропорции, закрепка, повторяемость, изготовимость - специалист, не выдумывать оценку |
| Google Flow и видео Мышки | flow-pixar-prompt-kb + animation-video-architecture | remotion-best-practices, remotion-captions, video-to-superprompt | Референс, анатомия, motion continuity, кадры и направление движения |
| КП, продажи промышленных установок, китайские поставщики | cn, human-writing, evidence-first-research, supplier-quotation-brief, b2b-evidence-outreach, customer-business-case, CRM-skills | b2b-outreach-suite, competitive-battlecard-builder, business-case-composer, deal-catchup | Указанные клиентом параметры, реальные источники и цены, никаких выдуманных обещаний |
| Фриланс-профили и будущие услуги | freelance-profile + knowledge/freelance-ai | brand-voice-pass, content-quality-auditor, answer-research | Достоверность навыков, правила площадки, не публиковать без контроля |
| Дизайн презентаций и документов | pptx-inspect, office-render-qa, kp-pptx-build | pptx, docx, xlsx (Anthropic), presentation-creator | PDF/слайды визуально проверены, полнота и шрифты |
| Поддержка и развитие базы знаний | external-skill-discovery, external-skill-threat-review, release-evidence-gate, evidence-first-research | skill-scanner, skill-creator, verification-before-completion, writing-skills | Лицензия, зависимости, отсутствие prompt injection и повторный аудит |
| Монетизация будущих веб-продуктов | свои бизнес-правила, research | stripe-best-practices, stripe-implementation-planner | Провайдер/страна доступны законно, никаких платежных операций без разрешения |

Не превращать "красивый метод" в универсальный закон. Например, советы по анимации Three.js не должны переопределять инженерную кинематику робота, а веб-оптимизация не должна ухудшать точность STEP.

**Примечание:** 15 локальных адаптаций перечислены с исходными blob SHA и ограничениями в [loaded-adapters.json](loaded-adapters.json). Их можно читать как методические инструкции; реальная инсталляция исходного FreeCAD/WinUI/Playwright, исполнение скриптов и тестирование физической ячейки остаются отдельными условиями.
