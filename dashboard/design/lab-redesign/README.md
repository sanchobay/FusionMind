# Редизайн лабы, этап 1: три варианта шага 4 «Check your own»

Только превью. Лаба (`dashboard/lab_app.py`, `dashboard/views/`, `dashboard/ui/`) не тронута.
Данные — те же выдуманные примеры (`dashboard/examples/`), проверенные тем же судьёй
(`dashboard/backend/lab_check.py`); FAIR = `fair.csv`, CAUGHT = `scored-on-tuning-data.csv`.

```bash
streamlit run dashboard/design_preview.py
```

Адрес: `?v=1|2|3&state=fair|caught&theme=light|dark`, `&still=1` выключает анимацию.

| Вариант | Идея | Шрифты (OFL, `fonts/`) | Акцент |
|---|---|---|---|
| 1. Protocol | Страница методического журнала: график ведёт, вердикт — строка результата рядом | Crimson Pro + Instrument Sans | кобальт |
| 2. Console | Аннунциатор испытательного стенда: три лампы загораются по очереди, потом табло вердикта | Big Shoulders + Instrument Sans | плазменный голубой |
| 3. Certificate | Ответ — документ на столе: гильош, пункты отмечаются, падает штамп, печать с хэшем | Gloock + Work Sans | сами чернила |

Во всех: зелёный и красный только для вердикта; шаги 1→4 — линия прогресса; график ошибок по случаям
(точки — случаи, вертикальная черта — средний случай; при CAUGHT красным — случаи, на которых метод
настраивали); для FAIR ещё полоса «A минус B» с зоной «разницы нет». Хэш-шрифт и все шрифты лежат локально
и встраиваются data-URI: офлайн, без CDN. `prefers-reduced-motion` и `still=1` отключают движение.

**Анимация** (одна, при открытии): правило *i* загорается в 350 + 520·*i* мс, вердикт — в 2000 мс
(штамп: масштаб 1,25→1 в варианте 1, «щелчок» табло в 2, падение штампа под углом в 3).
Кадры: `screens/anim-v*-150ms.png` (всё погашено), `-1150ms` (два правила), `-2700ms` (итог).

**Не QR.** Квадратный знак — симметричный «отпечаток» хэша, не QR-код: настоящий QR требует библиотеки
(например `segno`, чистый Python), её нет в `requirements-lock.txt` — нужно решение владельца (ADR-010).

**Скриншоты** `screens/`: `v{1,2,3}-{fair,caught}-{light,dark}-{1440,1280}.png` (вся страница),
`current-*` — лаба как есть, до редизайна.

## Референсы (ссылки не перепроверялись в этой сессии)

- Linear — https://linear.app — сдержанный тёмный интерфейс с одним акцентом и плотной шкалой шрифта (вариант 2).
- Vercel, проверки деплоя — https://vercel.com/docs/deployments — проверки идут строками и загораются по очереди (последовательность правил).
- GitHub status checks — https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/about-status-checks — «прошло / не прошло» одной строкой с меткой (список правил).
- Stripe Press — https://press.stripe.com — книжная типографика, где шрифт сам становится изображением (вариант 1).
- Observable Plot, dot/strip — https://observablehq.com/plot/marks/dot — точечная «полоса» на случай вместо гистограммы (график ошибок).
- Our World in Data — https://ourworldindata.org — график с подписью простыми словами и строкой источника (подпись «Figure 1»).
- NASA Graphics Standards Manual — https://standardsmanual.com/products/nasa-graphics-standards-manual — инженерная дисциплина надписей панелей (вариант 2).
- Гильош на защищённой бумаге — https://en.wikipedia.org/wiki/Guilloché — фон сертификата из тонких колец (вариант 3).
