# FusionMind · A0 poster · задание для Claude (Opus) в НОВОМ отдельном чате приложения Claude Code

Для Ельжана: открой новый чат в приложении Claude Code (модель Opus) в папке `C:\Projects\FusionMind-presentation\v4\poster\` и вставь текст начиная с «ЗАДАНИЕ» до конца. Этот чат не должен трогать второй чат Claude (слайды, листовка, QR-сайт по TASK-WIS14).

---

## ЗАДАНИЕ

Ты делаешь научный постер A0 для финала WISPO 2026 (Бали, 10–13 декабря; выставка постеров и судейство 11 декабря, 09:00–11:30). Команда FusionMind, Team ID KAZ-WISPO-2026-0001, три участника. Заказчик: Ельжан (дизайн и продукт). Науку ведёт Санжар, его пакет от 8 декабря — канон текстов и чисел. Третий участник, Ахмад, пробовал сделать постер, но получился просторный «красивый дизайн» без научной плотности. Нужен постер, который **выглядит научно и при этом красиво**, как постер на сильной научной конференции: с вопросом, методом, схемами, уравнением, планом опыта, числами инженерных проверок, таблицей статуса, ограничениями, литературой, командой и QR.

### Результат
Один постер A0, портрет, 841 × 1189 мм, векторный PDF для печати + PNG-превью, плюс редактируемый исходник. Все файлы только в `C:\Projects\FusionMind-presentation\v4\poster\`.

### Аудитория
Члены жюри WISPO у стенда.
- **Взгляд с 1,5 м за 3 секунды:** видно название, главную строку и исследовательский вопрос, и понятно, что это научная работа.
- **Чтение вблизи (0,5–1 м):** вопрос, модель и уравнение, обе стратегии поиска при равном бюджете, план опыта, инженерные проверки, честный статус, ограничения, литература.

Критерии жюри для выставки (Guideline p. 16, по 20 баллов): 1 Scientific Originality; 2 Scientific Methodology; 3 Research Impact & Relevance; 4 Poster Design & Visual Communication («Well-structured, visually appealing, readable poster that communicates key ideas and findings»); 5 Clarity & Interaction with Judges. Проверь, что каждый критерий виден на постере.

### Входные файлы (`C:\Projects\FusionMind-presentation\v4\poster-brief\inputs\`)
- `01-elzhan-3-pdfs/` — три PDF, которые прислал Ельжан:
  - `01-Sanzhar-poster-concept-A-dark.pdf`: концепт A Санжара, тёмный, «лабораторная панель». Самый сильный по научному содержанию и по виду.
  - `02-Sanzhar-poster-concept-B-journal.pdf`: концепт B Санжара, светлый журнальный, кобальтовый блок с вопросом.
  - `03-Organizer-Regulations-and-Layout-Booth.pdf`: правила стенда (размеры панели, запрет гвоздей и клея). Требований к содержанию постера там нет.
- `03-organizer/WISPO_2026_Final_Round_Guideline.pdf`: руководство финала. Стр. 14 — рекомендуемая структура постера, стр. 16 — критерии.
- `02-sanzhar-texts/Poster-text.md`, `Manuscript.md`, `Abstract-193w.md`, `Engineering-evidence.md` — канон текста и чисел. `TRD-claims-policy.md` §9 — что можно и нельзя говорить. `Poster-Design-comparison.md`, `Poster-Unconfirmed-team-details-checklist.md`.
- `04-poster-reference/` — ещё два постера Санжара (baseline, redesign), сводный PNG всех четырёх, исходники HTML/SVG концептов A и B (схемы можно взять оттуда, не перерисовывать заново).
- `05-figures/` — `legacy-disturbance-1440px.png` (график из демо Санжара), наши SVG из v3: `fig1-loop.svg`, `fig2-searches.svg`, `fig3-order.svg`.
- `06-fonts/` — открытые шрифты (OFL): Big Shoulders, Outfit, Geist Mono, Instrument Sans/Serif, IBM Plex Mono, Barlow, Martian Mono.
- `07-previous-brief/` — прошлая памятка для третьего участника (от 7 декабря; правила постера там устарели по срокам, но список блоков полезен).

### Требования организаторов (проверено по файлам)
- Guideline p. 14: «A0 size poster. The committee does not provide foam boards. Tools and supplies to attach the poster to the booth wall will be provided.»
- Guideline p. 14, «Recommended poster structure» (рекомендация, не обязательное правило):
  - верхняя полоса: **event Logo** (слева) · **FLAG / COUNTRY OF ORIGIN** (по центру) · **Organizer logo** (справа);
  - под ней **PROJECT TITLE**;
  - две колонки: слева Introduction → Data and discussion → Recommendation; справа Method → Conclusion;
  - внизу на всю ширину **References**.
  - Сохрани эту структуру: та же верхняя полоса, те же названия разделов, тот же порядок чтения. Сетку внутри можно сделать плотнее.
- Booth regulations: задняя панель стенда 100 см в ширину и 250 см в высоту, стол 100 × 50 см, высота стола 70 см. A0 портрет (84,1 см шириной) помещается; A0 альбомный (118,9 см) — нет. **Значит, только портрет.**
- Крепление: гвозди запрещены, клей и наклейки со следами запрещены, вещи подвешивают на тонкой проволоке к металлической планке над перегородкой.
- Официальных файлов логотипов WISPO / организаторов и флага в пакете нет. Оставь в верхней полосе три аккуратные рамки-слота точно по шаблону (Event logo · Flag / Country of origin · Organizer logo). Не рисуй логотипы и флаг сам. В центральный слот можно поставить текст «Kazakhstan» без флага, если Ельжан подтвердит. Спроси его одним вопросом в отчёте.

### Содержание: точный английский текст (из пакета Санжара, поправлен на коды и гипотезу)
Используй эти формулировки. Если хочешь перефразировать, делай это только ради краткости и не меняй смысл; каждую правку перечисли в отчёте.

**Шапка**
- Зарегистрированное название (дословно, с двоеточием): **FusionMind: AI-Driven Optimization and Intelligent Control of Fusion Propulsion Systems for Deep Space Exploration**
- Подзаголовок (обязателен рядом с названием, TRD §9.1): *A reduced-order, fusion-propulsion-inspired control and optimization study.*
- Главная строка (Санжар, дословно): **A fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model.**
- Строка статуса (дословно Санжара): Research prototype · no fusion or plasma simulation · controller tuners implemented · experiments pending
- Команда: Sanzhar Kuralbay (NSPM, Almaty) · Turatbek Yelzhan (NSPM, Almaty) · Mukhametkaliev Akhmad (Innoverse, Taldykorgan) · Team ID KAZ-WISPO-2026-0001
  - Написание имён — как в сообщении Санжара от 8 декабря. Порядок имени Ельжана («Turatbek Yelzhan») он ещё не подтвердил: отметь это в отчёте. Роли на постер не ставь: они неизвестны.

**Introduction**
- Research question: *Can cross-entropy search find PID settings with lower tracking error than a grid search with the same budget, when both are judged on simulated cases they have not seen?*
- Why a fair comparison is hard: A search can appear stronger when it gets more simulator calls or when the evaluation reuses tuning cases. The benchmark matches the search budgets and the tuning inputs, keeps a separate set for evaluation, and records the inputs and outputs for checks.
- **Убрать** фразу «Hypothesis: cross-entropy search will reduce tracking error by a practically important amount…» (статья l.27, постер A). Если вопрос гипотезы нужен, пиши нейтрально: «We will test whether the two searches differ under these conditions.»

**Method**
- Figure 1. One-state feedback loop: Target r[k] → PID controller (error · accumulated error · filtered derivative) → Clip and delay (clip the command, then delay d steps) → One-state model. Disturbance w[k] enters the model. Noisy measurement returns to the PID.
- Уравнение модели (убрать маркер [S], написать словами «simplified one-state model»):
  **x[k+1] = x[k] + α(K · u_eff[k] − x[k]) + w[k]**
  x — dimensionless state; u_eff — clipped command, delayed by d ≥ 0 integer steps; α — speed of response (0 < α ≤ 1); K — gain (K > 0); w — disturbance.
- Figure 2. Two searches tune the same PID (schematic, not data): Grid search scores a fixed set of gain combinations. Cross-entropy search scores sampled gains and refits its sampling distribution to the top-ranked candidates [2].
- Held identical for both: controller structure and gain bounds · tuning objective: mean episode tracking error · simulator-call budget · ordered tuning cases · reserved test cases with the same plant parameters, disturbance and noise in each pair.
- Score: **IAE = dt · Σ |r[k] − y[k]|** — Integrated absolute tracking error over the full episode; lower means less tracking error. The planned primary contrast is cross-entropy IAE minus grid-search IAE on each reserved pair. Failures stay in the report with paired and per-controller counts and a bootstrap interval.
- Figure 3. Planned workflow · protected steps pending: Now (harness implemented, engineering checks recorded) → 1 Freeze rules → 2 Tune → 3 Freeze gains → 4 Held-out test → 5 Verify and report. Можно дополнить нашим v3 `fig3-order.svg`: четыре нечестных способа выиграть и ответ стенда (more tries → equal budget; a test seen before → separate unseen cases, used once; the best of many runs → one registered final run, every attempt logged; an edited result file → fingerprints and a recomputation check).

**Data and discussion**
- Recorded engineering checks (только из `Engineering-evidence.md` и статьи Санжара):
  - **331** local pytest tests passed at revision 6de9fde (7 December engineering record). Earlier compatibility checks matched all 42 legacy golden cases exactly.
  - **3** synthetic run pairs from two test fixtures. Ordered input hashes, candidate CSVs and summary JSONs matched within each pair.
  - **1** host. An offline Python rebuild reproduced the environment fingerprint on the same Mac and macOS build.
  - **1** newline. A verifier accepted a disposable copy of a saved practice run unchanged and rejected it after one newline was added to its episode CSV, relative to a trusted SHA-256 manifest.
- Figure 4. Legacy demo · illustrative · not evidence (`05-figures/legacy-disturbance-1440px.png`): The shaded interval is a temporary disturbance. The solid response dips below the dashed target and returns toward it. Это растр 1440 px, в постерах Санжара он стоит при ~111 ppi: не увеличивай его, не перерисовывай кривую.
- Таблица статуса (простыми словами, без внутренних кодов):
  | Part | Status |
  |---|---|
  | Simulator, PID controller, both tuners, evaluation harness | Implemented and exercised in engineering checks |
  | Formal acceptance of the simulation core and infrastructure | Pending team sign-off |
  | Rules freeze, gains freeze, held-out comparison | Pending · not run before WISPO |

**Conclusion**
- The simulator, PID controller, tuners and evaluation harness are implemented. The engineering checks do not establish which search produces lower tracking error; that depends on the preregistered held-out evaluation, which is pending.
- Limitations: Plasma, reactor, nozzle, thrust, hardware and energy modeling are outside the current scope; physical modeling and hardware evidence are future work. Exact repeats cover the exercised fixtures on one Mac and macOS build; cross-platform repeatability is undemonstrated. Someone with the relevant files or seeds could bypass the safeguards, so operator discipline, recorded attempts and teammate review matter.

**Recommendation**
- Freeze the rules before tuning and lock the gains before the reserved test. Record every attempt. Report the paired tracking difference, uncertainty and failure counts under the frozen decision rule.
- Potential applications include teaching fair controller comparisons and screening tuning methods in simplified feedback models. These uses remain to be evaluated.

**References** (только эти две, проверенные Санжаром; больше не добавлять)
- [1] Rivera, D. E., Morari, M., and Skogestad, S. (1986). Internal Model Control. 4. PID Controller Design. Industrial & Engineering Chemistry Process Design and Development, 25(1), 252–265. DOI 10.1021/i200032a041.
- [2] de Boer, P.-T., Kroese, D. P., Mannor, S., and Rubinstein, R. Y. (2005). A Tutorial on the Cross-Entropy Method. Annals of Operations Research, 134(1), 19–67. DOI 10.1007/s10479-005-5724-z.
- Убрать пояснения «[S] Simplifying assumption. [F] Future work.»

### QR — сразу на постере
QR ведёт на страницу-визитку с тремя ссылками: код, демо-видео, материалы. Её сейчас разворачивает другой чат Claude.
- Файл QR появится в `C:\Projects\FusionMind-presentation\v4\qr\` (SVG + PNG). Если он уже есть, вставь его.
- Если файла нет, поставь точный слот: квадрат **не меньше 6 × 6 см** на A0, белый фон, тихая зона не меньше 4 модулей, подпись **«Code · demo video · materials»**. В исходнике пометь слой `QR-SLOT`, чтобы файл можно было подставить без переверстки.
- Лучшее место — рядом с References или в нижнем углу, в блоке команды. QR не должен конкурировать с названием.
- Когда файл появится, подставь его и проверь, что декодер читает URL (например, `zbarimg` или Python).

### Направление дизайна: «научно и красиво»
Наше мнение (гипотеза, можно спорить с доказательствами): прошлые варианты проигрывали не цветом, а плотностью научной информации и иерархией. В B много пустого поля слева, в A декоративная орбита в шапке. Нужен вид журнальной статьи или постера конференции по системам управления (IEEE CDC / IFAC): строгая сетка, настоящие рисунки с подписями, уравнения, таблицы, литература.
- Чёткая сетка из 3–4 колонок внутри рекомендуемой организаторами структуры. Выравнивание по сетке, одинаковые отступы.
- Настоящие рисунки, пронумерованные, с подписью «Figure N. …»: контур регулирования, две стратегии поиска при равном бюджете, план опыта, график возмущения. Схемы только векторные, нарисованные в SVG/HTML/LaTeX по содержанию проекта.
- Уравнения набраны как формулы (курсив для переменных, индексы), а не как текст.
- Плотность как у научного постера, но с иерархией: название ≥ 90 pt, заголовки разделов ≈ 44–60 pt, основной текст ≥ 24–28 pt, подписи рисунков ≥ 18–20 pt, References ≥ 16 pt.
- Один акцентный цвет плюс нейтральная база. Второй цвет, если нужен, только для «pending / not evidence».
- Никаких декоративных элементов: орбит, звёзд, ракет, реакторов, свечений, фоновых текстур, «космических» картинок. Никаких стоковых изображений и картинок, сгенерированных ИИ.
- Шрифты из `06-fonts/` (OFL). Не больше двух семейств.
- Светлый или тёмный фон — реши по эскизам. Учти, что тёмный фон расходует много краски и может давать полосы при печати (замечание Санжара).

### Порядок работы
1. **Скиллы.** Поставь их в папку постера, на уровне проекта (см. раздел «Установка скиллов» ниже). Прочитай SKILL.md каждого.
2. **Изучи входы.** Прочитай три PDF Ельжана (отрендери и посмотри глазами), Guideline p. 14 и 16, Poster-text, Manuscript, Engineering-evidence, TRD §9. Посмотри исходники концептов A и B и наши SVG.
3. **Три разных эскиза раскладки** (миниатюры, например PNG в масштабе A3): разные сетки и разная подача рисунков, например (a) классическая 3-колоночная конференц-сетка на светлом фоне, (b) плотная «лабораторная» на тёмном без декора, (c) вариант по структуре организаторов с крупной центральной схемой. На каждом эскизе уже должны стоять все блоки содержания и слот QR, пусть и условно. Коротко: чем каждый силён и чем рискует по 5 критериям.
4. **СТОП.** Покажи три эскиза Ельжану и жди, какой он выберет. До его ответа полный постер не делай.
5. **Полный A0** по выбранному эскизу: векторный PDF + PNG-превью (150 dpi) + исходник.
6. **Проверка «как с 1,5 м»:** уменьши превью до размера, который видит человек с 1,5 м (примерно 1/4–1/6 линейного размера, или посмотри превью шириной ~600 px). Проверь, что за 3 секунды читаются название, главная строка и вопрос. Потом проверь чтение вблизи: размеры шрифтов по таблице выше, контраст (WCAG AA).
7. **Проверка слов и фактов:** прогони pdftotext по PDF и проверь список запретов ниже. Каждое число на постере сверь с `Engineering-evidence.md` или статьёй и запиши, откуда оно (файл, строка).
8. **Финал:** один круг самокритики в роли строгого члена жюри по 5 критериям, исправь найденное, выдай файлы.

### Запреты по содержанию
- «AI», «intelligent», «optimization» — только внутри зарегистрированного названия (оно освобождено от проверки, если рядом стоят подзаголовок и строка статуса, TRD §9.1). Больше нигде.
- Нельзя: AI-powered, AI controller, machine learning, neural network, learns, validated, realistic, flight-ready, breakthrough, first, tamper-proof, cannot be cheated.
- Никаких чисел про тягу или двигатель, никаких намёков, что моделируется плазма, реактор или двигатель.
- Никакого победителя и никакого исхода сравнения: сравнительный опыт до WISPO не проводится. План показываем как план, статус честный: «experiments pending».
- Никаких внутренних кодов в тексте для зала: G0, G1, G2, G2b, M2, M6-I, G4-I, C-xx, [S], [F], TRD, ADR. Только простые слова.
- Никаких выдуманных результатов, чисел, ссылок, логотипов. Только числа из `Engineering-evidence.md` и статьи Санжара, только две ссылки выше.
- Не писать «both teammates»: в команде трое.

### Жёсткие правила работы
- Только модель Opus. Никакого Fable.
- Никаких git add / commit / push / PR. Ничего не деплоить.
- Не открывать `.env`, ключи, токены. Скиллы `scientific-schematics`, `latex-posters` и `scientific-slides` умеют генерировать картинки через OpenRouter API key: **не используй эту функцию и не ищи ключи.** Схемы рисуй сам в векторе.
- Никаких защищённых запусков. Не открывать `results\tier1-v1\test`. Не трогать `src\fusionmind`.
- Не редактировать файлы Санжара и пакет `sanzhar-2026-12-08\`, а также v1, v2, v3. Только читать.
- Писать только в `C:\Projects\FusionMind-presentation\v4\poster\`. Папки `v4\qr\`, `v4\qr-site\`, `v4\slides\`, `v4\handout\` и файлы `v4\STATUS.md` принадлежат другому чату: их не менять (QR из `v4\qr\` можно только читать и копировать).
- Не трогать `C:\Users\TRXpc\a360`, `C:\Users\TRXpc\a360-work\`, сессию Боба, Windows Terminal pid 30492.
- Никому ничего не отправлять. Вопросы к людям пиши в `v4\poster\STATUS-poster.md`.
- Разрешения: режим Auto, не bypassPermissions.

### Установка скиллов (Claude Code на Windows, уровень проекта)
Пути проверены через GitHub 8 декабря: все девять папок существуют в ветке `main`.

PowerShell:
```powershell
$Poster = "C:\Projects\FusionMind-presentation\v4\poster"
New-Item -ItemType Directory -Force -Path "$Poster\.claude\skills" | Out-Null
$Tmp = Join-Path $env:TEMP "fm-poster-skills"
Remove-Item -Recurse -Force $Tmp -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force -Path $Tmp | Out-Null
git clone --depth 1 https://github.com/anthropics/skills.git "$Tmp\anthropics-skills"
git clone --depth 1 https://github.com/K-Dense-AI/scientific-agent-skills.git "$Tmp\kdense-skills"
foreach ($s in "canvas-design","frontend-design","theme-factory","brand-guidelines") {
  Copy-Item -Recurse -Force "$Tmp\anthropics-skills\skills\$s" "$Poster\.claude\skills\$s"
}
foreach ($s in "pptx-posters","latex-posters","scientific-schematics","scientific-visualization","scientific-slides") {
  Copy-Item -Recurse -Force "$Tmp\kdense-skills\skills\$s" "$Poster\.claude\skills\$s"
}
Get-ChildItem "$Poster\.claude\skills" -Recurse -Filter SKILL.md | Select-Object FullName
```
Если git clone не проходит (нет сети или git), не ставь ничего в систему. Запиши это в STATUS-poster.md и работай дальше.

Как применять:
- `pptx-posters`, `latex-posters`: правила вёрстки научного постера, проверка PDF перед печатью. Инструмент выбирай по тому, что установлено на ПК (HTML/CSS → печать в PDF через Chrome/Edge, PPTX, LaTeX). Исходники концептов Санжара сделаны в HTML/CSS + SVG.
- `scientific-visualization`, `scientific-schematics`: честные подписи, оси, единицы; схемы.
- `canvas-design`, `frontend-design`, `theme-factory`: композиция, типографика, палитра. `brand-guidelines` — только как пример оформления бренд-правил, цвета Anthropic не использовать.

### Что считается готовым
- A0 портрет 841 × 1189 мм, одна страница, векторный PDF, шрифты встроены, PNG-превью 150 dpi, исходник.
- Верхняя полоса по шаблону организаторов (три слота), все разделы рекомендуемой структуры на месте.
- Все блоки содержания: вопрос, метод со схемой контура и уравнением, две стратегии поиска при равном бюджете, IAE, план опыта, инженерные числа, таблица статуса, ограничения, рекомендация, литература (2), команда из трёх, QR (файл или слот ≥ 6 × 6 см).
- Запрещённые слова, внутренние коды, «both teammates», гипотеза о снижении ошибки — 0 вхождений.
- Каждое число привязано к источнику.
- Проверка с 1,5 м пройдена.

### Что прислать в отчёте (`v4\poster\STATUS-poster.md`)
- Первая строка: RUNNING / THUMBNAILS READY — WAITING FOR ELZHAN / ALL DONE / BLOCKED: причина.
- Какие скиллы установлены (список папок).
- Три эскиза: пути к PNG и 2–3 строки о каждом.
- После выбора: пути к PDF, PNG и исходнику; таблица «число → источник»; результат проверки слов; результат проверки «как с 1,5 м»; самооценка по 5 критериям жюри; открытые вопросы (логотипы и флаг, порядок имени Ельжана, QR-файл, вылеты под печать 3–5 мм).
