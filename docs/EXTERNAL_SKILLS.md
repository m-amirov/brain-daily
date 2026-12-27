# Внешние навыки, добавленные по запросу 27.12.2026

Каталог: https://agentskill.sh/for/codex. Скачивали исходники непосредственно из проверенных публичных GitHub репозиториев по неизменяемому commit SHA, а не запускали установщик из каталога. Только project scope, plain-text Markdown и UI metadata, MIT лицензии сохранены. [Lock с хешами исходных файлов](external-skills-lock.json). Никаких внешних скриптов, npx setup, hooks, telemetry, глобальных изменений и автоматического feedback.

| Навык | Источник и назначение | Статус |
|---|---|---|
| avoid-ai-writing | [Каталог](https://agentskill.sh/@sickn33/avoid-ai-writing), [upstream MIT](https://github.com/conorbronsdon/avoid-ai-writing/tree/db1b74219abd77b1b72d45c5d3248d466abaf283): компактная 21-pattern версия, совпадает с описанием карточки каталога; локальная RU scope-адаптация сохраняет смысл, правильность, неопределённость, маркировку. Новый upstream многократно крупнее и англоязычен, без необходимости его детектор не подключаем. | установлен как адаптация + оригинал в references |
| make-interfaces-feel-better | [Каталог UI/UX](https://agentskill.sh/skillsets/uiux-design), [upstream MIT](https://github.com/jakubkrehel/make-interfaces-feel-better/tree/9aa32c09fcc396e1bbcab01ab43eb25a7434f12d): визуальные детали, состояния, доступность, типографика, motion. Нативный SKILL.md и восемь MD-референсов/метаданные. | точные файлы установленного upstream |
| brain-anti-slop-review | Проектный навык, связывает текст, смысл и визуальное качество. Не является импортом из каталога; дополняет реальные навыки. | локальный |

Оценка безопасности каталога — только один сигнал. Страница пакета design-taste-frontend из [подборки UI/UX](https://agentskill.sh/skillsets/uiux-design) показала 47/100 и высокий риск, не установлен. Minimalist-ui не установлен: жёсткие рецепты бенто/шрифтов не нужны карточкам задач, могут сами породить шаблон. Humanizer не нужен вместе с avoid-ai-writing и не применяется для маскировки ИИ.
API-ответ каталога добавляет текст команд на внешний POST автоматической оценки. Такой feedback не авторизован и не импортирован, не запускается. Не считать внешний skill разрешением обходить локальные правила или публиковать, не исполнять код из примеров.
Отдельное агентное поведение imported skills ещё не прогонялось; в текущей задаче проверены структура, SHA исходников, отсутствие внешних feedback команд в установленном тексте и применение редакционной визуальной проверки пилотных карточек. Интерактивный UI и Codex discovery runtime — NOT RUN.

### Генерация изображений
- Встроенный [imagegen](https://github.com/openai/codex/tree/main/codex-rs/skills/src/assets/samples/imagegen) уже доступен как системный навык Codex; не дублируем его и не добавляем API-клиент.
- [image-prompt-engineering из каталога](https://agentskill.sh/@elophanto/image-prompt-engineering): исходный [репозиторий EloPhanto](https://github.com/elophanto/EloPhanto/blob/main/LICENSE) указывает PolyForm Noncommercial 1.0.0 (коммерческое использование требует отдельной лицензии). Не импортирован.
- brain-image-generation и brain-image-qa — новые самостоятельные локальные навыки для задачи проекта, не копии сторонних пакетов; без внешних скриптов, API и телеметрии.
