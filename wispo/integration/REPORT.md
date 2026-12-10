# wispo/integration: отчёт (2026-12-10)

Ветка `wispo/integration` создана от `main` = `a5df440`. В `main` ничего не пушилось и не мёржилось, PR не открыт,
ничего не задеплоено, финальный прогон на test не запускался, новый репозиторий не создавался.
Санжар разрешил агенту commit, push и merge только в эту ветку. Для этого локально ослаблены `.claude/settings.json`
и правило 9 в `AGENTS.md`. Эти правки не закоммичены и после работы откачены.

## 1. Что слито

| Коммит | Что |
|---|---|
| `d1ce618` | merge `feature/judge-mode` (`a931cfd`): лаба (`dashboard/lab_app.py`, вариант 2 по умолчанию), `src/fusionmind_judge/`, README, LICENSE (MIT, предложена), `docs/IMPACT.md`, QR-сайт, `.streamlit/config.toml`, `wispo/judge/`. Конфликтов нет. |
| `a43ae4a` | merge `sanzhar/cleanup` (`d9fd7db`): перенос устаревшего в `archive/`, удаление файлов организаторов, `.claude/` и `.agents/` убраны из Git (остаются локально, в `.gitignore`), правки docs и `wispo-materials`, `wispo/cleanup/`. Два конфликта, решены ниже. |
| `98d9a91` | `requirements.txt` из `deploy/streamlit-cloud` (`c7516d4`): `-r requirements-lock.txt` и `-e .`. |
| `81bbb65` | `wispo/integration/make_public_snapshot.sh`: сборка чистого снимка (способ A). |
| следующий | этот отчёт. |

Итог против `main`: 166 файлов, +3443 / −31779 строк. Почти всё удалённое — PDF организаторов, удалённые в cleanup.

## 2. Как разрешены конфликты (по `wispo/cleanup/CONFLICTS.md`)

**`wispo-materials/v4/_tools/TEAM.toml`**: оставлена строка из cleanup:
`role = "product, dashboard, design (with Claude Code)"`. Остальные правки cleanup (роль Санжара, плейсхолдер Ахмада,
`ai_tools`, комментарии) слились автоматически.

**`README.md`**: за основу взята версия из `feature/judge-mode`. В неё перенесены пункты cleanup:
- Hunk A: оставлены блок «In one minute» и таблица «Open». Под `## Project status` добавлено предложение cleanup
  «Gate status is unchanged since the latest RESEARCH_LOG entry (8 December).»
- Hunk B: оставлены строки judge-mode. Две строки Dashboard объединены в одну, дословно по тексту из CONFLICTS.md.
  Добавлена строка `Sibling packages` из cleanup. Строка `Legacy app` осталась от judge-mode.
- Hunk C: оставлен текст judge-mode о запуске дашборда. Предложение cleanup о тестах убрано: его заменяет раздел
  «Reproduce the checks».
- Оба места с «has not been published» (в «In one minute» и в строке «Experimental results») заменены на
  «The final protected run has not been run.»
- Сверх CONFLICTS.md: в таблицу «Open» добавлена одна строка про лабу (`python dashboard/run_lab.py` локально;
  онлайн после деплоя на Streamlit Cloud, главный файл `dashboard/lab_app.py`). Помечена как
  «demonstration · made-up data · not evidence».

**Расхождения без Git-конфликта, которые остались** (CONFLICTS.md, «Consistency points»; решает Санжар):
1. Инструменты ИИ: в `ai_tools` из TEAM.toml (cleanup) указаны Claude Code, OpenAI Codex и ChatGPT Work. В README
   «Use of AI tools» назван только Claude Code, а для Санжара и Ахмада стоит `[to confirm with Sanzhar]`.
2. Роли: в README у Санжара «science (scientific decisions; owner of the repository)», в TEAM.toml — «science and protocol».
3. Сгенерированная `wispo-materials/v4/qr-site/index.html` всё ещё показывает старые роли из judge-mode:
   «scientific decisions» у Санжара, «product, dashboard, design» у Ельжана, роль Ахмада. Источник TEAM.toml теперь другой.
   Страница не пересобиралась: на Vercel сайт деплоится с ПК Ельжана, и пересборка поменяет текст на живом сайте.
   Пересобрать (`build_site.py`) после того, как роли согласованы. Роль Ахмада `[уточнить у Ахмада]` builder скрывает.
4. LICENSE (MIT) по-прежнему «proposed», ждёт подтверждения Санжара.

## 3. requirements.txt и Streamlit Cloud из одной ветки

Теперь в `wispo/integration` есть всё, что нужно Cloud: `requirements.txt`, `.streamlit/config.toml` (раздача статики,
чтобы грузились шрифты, и цвет акцента) и лаба. Других файлов зависимостей (`Pipfile`, `environment.yml`, `uv.lock`,
`packages.txt`) нет ни в корне, ни в `dashboard/`. Значит, Cloud возьмёт корневой `requirements.txt`.

Проверка как на Cloud: `git archive HEAD` в пустую папку (без `.git`), чистый venv на Python 3.11.
- `pip install -r requirements.txt` → exit 0, streamlit 1.67.0; `pip check` → «No broken requirements found».
- Запуск `streamlit run dashboard/lab_app.py --server.headless true` без `run.py` → `/_stcore/health` отвечает «ok».
- Шрифты `/app/static/fonts/*.woff2` → 200 `font/woff2`. В Chromium Barlow 400/500/600 и Martian Mono имеют статус «loaded».
- Все три шага (`?step=rig|judge|cert`) открываются, вопросы шагов на месте. Исключений на странице нет, page errors нет.

## 4. Чистый снимок для публикации (способ A из `wispo/cleanup/PUBLISH.md`)

Снимок собран только локально. Репозиторий не создавался, ничего не публиковалось. Скрипт закоммичен, снимок
можно пересобрать с любого коммита:

```bash
bash wispo/integration/make_public_snapshot.sh <commit> <пустая-папка>
```

Что делает скрипт:
1. Берёт дерево коммита через `git archive`, без истории и без `.git`.
2. Убирает `archive/`, `.claude/` и `.agents/`. Последние два в дереве уже не отслеживаются после cleanup; удаляются на всякий случай.
3. Убирает `wispo-materials/sanzhar/jury-set/01-Poster-A0/FusionMind-A0-Poster.pdf` (в нём логотипы организатора).
   Чтобы набор оставался согласованным:
   - из `jury-set/SHA256SUMS` удаляется строка этого PDF, остальные хэши и `CONTENTS.txt` не меняются;
   - кладётся `01-Poster-A0/NOT-INCLUDED.md` с объяснением;
   - из корневого README убирается ссылка на этот PDF, а ссылка на постер v4 остаётся.
4. Проверяет:
   - ни один исключённый путь и ни один файл организаторов (логотипы, `poster-brief/inputs/03-organizer`) не вернулся;
   - `sha256sum -c` по `jury-set/SHA256SUMS` проходит.
5. Пишет:
   - `FILES.txt` (все пути);
   - `SHA256SUMS` (хэш каждого файла);
   - архив `fusionmind-public-<sha>.tar.gz`, воспроизводимый: два прогона дают байт в байт одинаковый архив.

Собранный снимок (с `81bbb65`, до коммита этого отчёта; сборка с вершины ветки добавит только этот файл):
- 666 файлов, 48 МБ в распакованном виде. Из них `wispo-materials/` 29 МБ, `dashboard/` 11 МБ, `wispo/` 7 МБ.
- Архив `fusionmind-public-81bbb65.tar.gz`, 38 МБ,
  sha256 `b2f82946e134efe959b42a3ed5cb1d0f68642c05254de5334a8e09200112a6fb`.
- Лежит в папке сессии (`/tmp/claude-0/s/487681279081/scratchpad/public-snapshot/`). Это временный контейнер,
  поэтому надёжный способ — пересобрать скриптом у себя.
- Против дерева ветки убрано 84 файла (83 из `archive/` и PDF постера) и добавлен 1 (`NOT-INCLUDED.md`).

**Проверить перед публикацией.** Эти файлы скрипт не трогает, решает команда:
1. **Личные e-mail в двух файлах:** `wispo/judge/PROMPT-CLAUDE-JUDGE.md` (строки 7 и 37) и
   `wispo-materials/reports/PROMPT-CLAUDE-TIER1-RUN.md` (строка 36). Их стоит убрать или вычеркнуть до публикации.
2. Внутренняя кухня в `wispo/`: `wispo/judge/` (промпт, прогресс, заметки о локальном исключении из правил),
   `wispo/cleanup/` и `wispo/integration/`. Публиковать ли их, решает команда. Скрипт можно дополнить одной строкой `rm -rf wispo`.
3. `AGENTS.md` и `CLAUDE.md` ссылаются на `.claude/` и `.agents/`, которых в снимке нет. Это безвредно, но заметно.
4. Номера PR (#8–#15) и хэши коммитов в docs указывают на приватный репозиторий. PUBLISH.md советует добавить об этом заметку.
5. LICENSE (MIT) пока «proposed».

Публикация (новый публичный репозиторий, первый коммит со снимком) — решение Санжара. Шаги описаны в PUBLISH.md, способ A.

## 5. Проверки (на вершине ветки, venv из чистой установки)

- `ruff check .` → All checks passed!
- `ruff format --check .` → 116 files already formatted
- `pytest tests` → 585 passed
- `pytest dashboard/tests` → 313 passed
- `git diff origin/main -- src/fusionmind configs` → пусто (ядро и configs не тронуты)
- Существующие тесты не менялись.

Решения людей: без изменений, ждут подписи Санжара. Зелёные тесты — не одобрение гейта.

## 6. Streamlit Cloud: что нажать (делает человек, агент не деплоил)

Нужен GitHub-аккаунт с доступом к `sanchobay/FusionMind` (Санжар как владелец или участник с доступом).

1. Открыть https://share.streamlit.io и нажать **Continue with GitHub** (или **Sign in**). При первом входе разрешить
   Streamlit доступ к GitHub. Репозиторий приватный, поэтому разрешить и доступ к приватным репозиториям:
   кнопка в настройках аккаунта Streamlit или запрос, который он покажет сам.
2. Справа вверху нажать **Create app**, затем выбрать **Deploy a public app from GitHub** (или **Yup, I have an app**).
3. Заполнить поля:
   - **Repository:** `sanchobay/FusionMind`
   - **Branch:** `wispo/integration`
   - **Main file path:** `dashboard/lab_app.py`
   - **App URL** (необязательно): `fusionmind-lab`. На этот адрес, `https://fusionmind-lab.streamlit.app`, уже ведёт
     кнопка «Open the lab» на QR-сайте.
4. Нажать **Advanced settings**: **Python version** → **3.11** (с более новой версией установка `-e .` упадёт:
   `requires-python >=3.11,<3.12`). Secrets не нужны, поле оставить пустым. Нажать **Save**.
5. Нажать **Deploy**. Первая сборка занимает несколько минут: ставится весь lock.
6. Проверить:
   - открывается шаг 1 «Can you make one method look better?», вариант 2;
   - шрифты не системные;
   - слайдер оранжевый;
   - работают `?look=1` и `?look=3`;
   - на шаге 3 сертификат собирается и ловит изменённый файл.
7. Доступ: у приложения из приватного репозитория по умолчанию может быть закрытый доступ. Чтобы его открыл любой
   человек из жюри, в меню приложения нажать **Share** (или **Settings → Sharing**) и сделать приложение публичным.
   Это открывает только приложение, не код. Код при этом остаётся приватным.
8. Если сборка упала, смотреть **Manage app → logs**. Обычные причины: не выбран Python 3.11 или выбрана не та ветка.
   Если нужно сменить Python или ветку, надёжный путь такой: удалить приложение (**Settings → Delete app**) и создать
   заново с теми же полями. Адрес `fusionmind-lab` освободится.

После слияния в `main` (решение Санжара) приложение можно пересоздать на ветке `main`.
