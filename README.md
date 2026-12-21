# neimark-sveden

Исходный код раздела **«Сведения об образовательной организации»** (`/sveden`) сайта АНО ВО «Университет НЕЙМАРК».

> ⚠️ Это **тестовый стенд Tilda** — проект `69121409` «ИТ-кампус НЕЙМАРК (тест)», домен https://represent-decided-kingsnake.tilda.ws.
> Это **НЕ** продакшн-сайт `neimark-it.ru`.

Раздел оформлен по Приказу Рособрнадзора № 1493 и Методическим рекомендациям v10.0.0 (микроразметка `itemprop`).
Выгрузка от 2026-12-21T19:01:16+03:00 (МСК, UTC+3), папка Tilda `11822409`.

## Страницы

| Заголовок | URL | pageid | Файлы | Тестовый стенд |
|---|---|---|---|---|
| Сведения об образовательной организации | `/sveden` | 483943709 | [index.html](pages/index/index.html) · [meta.json](pages/index/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden |
| Основные сведения | `/sveden/common` | 483943909 | [index.html](pages/common/index.html) · [meta.json](pages/common/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden/common |
| Структура и органы управления образовательной организацией | `/sveden/struct` | 483944109 | [index.html](pages/struct/index.html) · [meta.json](pages/struct/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden/struct |
| Документы | `/sveden/document` | 483944209 | [index.html](pages/document/index.html) · [meta.json](pages/document/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden/document |
| Образование | `/sveden/education` | 483944409 | [index.html](pages/education/index.html) · [meta.json](pages/education/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden/education |
| Образовательные стандарты и требования | `/sveden/edustandarts` | 483989509 | [index.html](pages/edustandarts/index.html) · [meta.json](pages/edustandarts/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden/edustandarts |
| Руководство | `/sveden/managers` | 483944509 | [index.html](pages/managers/index.html) · [meta.json](pages/managers/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden/managers |
| Педагогический состав | `/sveden/employees` | 483944809 | [index.html](pages/employees/index.html) · [meta.json](pages/employees/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden/employees |
| Материально-техническое обеспечение и оснащенность образовательного процесса. Доступная среда | `/sveden/objects` | 483944909 | [index.html](pages/objects/index.html) · [meta.json](pages/objects/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden/objects |
| Стипендии и меры поддержки обучающихся | `/sveden/grants` | 483945409 | [index.html](pages/grants/index.html) · [meta.json](pages/grants/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden/grants |
| Платные образовательные услуги | `/sveden/paid_edu` | 483945009 | [index.html](pages/paid_edu/index.html) · [meta.json](pages/paid_edu/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden/paid_edu |
| Финансово-хозяйственная деятельность | `/sveden/budget` | 483945209 | [index.html](pages/budget/index.html) · [meta.json](pages/budget/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden/budget |
| Вакантные места для приема (перевода) обучающихся | `/sveden/vacant` | 483945309 | [index.html](pages/vacant/index.html) · [meta.json](pages/vacant/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden/vacant |
| Международное сотрудничество | `/sveden/inter` | 483945509 | [index.html](pages/inter/index.html) · [meta.json](pages/inter/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden/inter |
| Организация питания в образовательной организации | `/sveden/catering` | 483945609 | [index.html](pages/catering/index.html) · [meta.json](pages/catering/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden/catering |
| Предписания органов, осуществляющих государственный контроль (надзор) в сфере образования | `/sveden/predpisaniya` | 483944309 | [index.html](pages/predpisaniya/index.html) · [meta.json](pages/predpisaniya/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden/predpisaniya |
| Образовательные программы к лицензированию | `/sveden/licensing` | 483945809 | [index.html](pages/licensing/index.html) · [meta.json](pages/licensing/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden/licensing |
| Руководители и эксперты | `/sveden/experts` | 483945909 | [index.html](pages/experts/index.html) · [meta.json](pages/experts/meta.json) | https://represent-decided-kingsnake.tilda.ws/sveden/experts |

17 страниц собраны в HTML-блоках T123; `/sveden/experts` — на Zero-блоках (дополнительно `pages/experts/blocks.json`).

## Структура

```
css/custom.css             общий custom.css проекта Tilda
pages/<slug>/index.html    отформатированный HTML страницы (по блокам, с комментарием recordid)
pages/<slug>/meta.json     метаданные страницы (pageid, title, alias, descr, folderid, блоки)
pages/experts/blocks.json  структура и JSON Zero-блоков страницы experts
manifest.json              сводная карта всех страниц
scripts/build_pages.py     сборка статического сайта в dist/ для GitHub Pages
```

## Как вести версионирование

1. Правки вносятся в Tilda (тестовый стенд), после публикации делается новая выгрузка поверх файлов репозитория.
2. `git diff` показывает изменения построчно (HTML отформатирован).
3. Один коммит — одна логическая правка; в сообщении указывайте страницу и основание (пункт Приказа № 1493 / МР).
4. Перед переносом на прод ставьте тег, например `v2026-12-21`.
5. Секреты, токены и `.env` в репозиторий не добавлять.

## Публикация на GitHub Pages

Исходники Tilda в `pages/<slug>/index.html` и `css/custom.css` не изменяются. Скрипт `python3 scripts/build_pages.py` собирает готовый сайт в `dist/`.

1. Откройте **Settings → Pages → Source: GitHub Actions**.
2. После пуша в `main` workflow `.github/workflows/pages.yml` опубликует сайт: https://danik-space.github.io/neimark-sveden/
3. Локально: `python3 scripts/build_pages.py` и откройте `dist/index.html` или поднимите любой статический сервер из каталога `dist/`.
