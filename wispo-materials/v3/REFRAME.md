# Новая главная мысль (пункт A задания WIS-13)

Суть: мы показываем не «ИИ управляет термоядерным двигателем», а способ честно проверить заявление «мой метод настройки лучше». Название проекта остаётся зарегистрированным, под ним всегда стоят подзаголовок, новая строка и строка состояния.

## 1. Строка под названием (письменная)

> A fair, checkable comparison of two ways to tune a controller, built to catch cherry-picked results and edited files.

Стоит на слайде 1, в листовке и в работе, сразу под подзаголовком
«A reduced-order, fusion-propulsion-inspired control and optimization study.»

Запасной вариант, осторожнее (если Санжару не нравится слово «catch» про подбор результатов):

> A fair, checkable comparison of two ways to tune a controller: the rules are fixed before the test, and an edited result file is caught.

## 2. Одна фраза вслух

> FusionMind is a test bench that keeps a tuning claim honest: both methods get the same budget, the rules are fixed before the test, and a changed result file is caught.

Первая фраза выступления:

> Anyone can claim that their search method wins. We built a way to check such a claim.

Слово «cherry-picked» при первом упоминании вслух поясняется: «chosen afterwards because they look good».

## 3. Проверка по правилам проекта

Правила: таблица в `docs/TRD.md:391–401` и `docs/ADR-004.md` (ветка `main`, коммит `6de9fde`).

| Что проверено | Правило | Итог |
|---|---|---|
| Нет слов «AI», «intelligent», «optimization», «optimizer» | `docs/TRD.md:401`: каждое такое слово должно указывать на модуль, тест и запуск или быть помечено «planned» | проходит: вместо них «search method», «ways to tune a controller» |
| Нет «AI-powered», «AI controller», «machine learning», «neural network», «learns» | `docs/TRD.md:395`, `docs/ADR-004.md:5–10` | проходит |
| Нет «validated», «realistic», «flight-ready», «breakthrough», «first» | `docs/TRD.md:397` | проходит |
| Нет слов про плазму, реактор, двигатель как про предмет расчёта | `docs/TRD.md:394` | проходит; на тех же страницах стоит «No plasma, reactor or engine is simulated.» |
| Нет чисел про тягу и двигатель, нет слова о том, какой метод лучше | `docs/TRD.md:397`; результата пока нет | проходит |
| Название показано только вместе с подзаголовком и строкой состояния | `docs/TRD.md:383–389` | проходит: на слайде 1, в листовке и в работе все три стоят в одном виде |
| «built to catch», а не «cannot be cheated» и не «tamper-proof» | `docs/TRD.md:370–373`: защита процедурная, намеренный ручной доступ она не останавливает | проходит: фраза говорит о назначении, не о гарантии. Предел сказан на слайде 9 («Unseen cases: procedure, not a lock») и в ответах жюри |
| «the rules are fixed before the test» | правила написаны, но не подписаны | проходит как описание порядка работы; рядом всегда сказано состояние на сегодня: «Rules written, not signed» |
| Нет внутренних кодов (G2, M6, B2, C, TRD, ADR и других) | задание WIS-13, раздел «Principle» | проходит |

Слово «AI» в материалах для жюри встречается только в названии проекта и в одной разрешённой фразе из ADR-004 (в ответе на вопрос «Where is the AI?»). Пока финального теста нет, к ней добавлено, что оценка ещё не проведена.

## 4. На что опирается каждое слово

| Слово | Что за ним стоит | Где |
|---|---|---|
| fair | одинаковое число попыток, одни и те же входы, одна оценка, сбои считаются | `docs/TRD.md:282–302` |
| checkable | любой результат пересчитывается из сохранённых файлов командой проверки; повтор на том же компьютере совпадает байт в байт | `docs/TRD.md:235–263`, пакет Санжара `03-Team-review/Engineering-evidence.md` |
| cherry-picked results | случаи, число попыток, оценка и единственное главное сравнение записываются до теста; защищённый запуск отказывается работать, если правила или код изменились после записи; повторный запуск теста остаётся в журнале | `docs/TRD.md:341–364`, `src/fusionmind/protocol.py:25` |
| edited files | у каждого файла результата есть отпечаток; изменённый файл не проходит проверку | команда `python -m fusionmind.cli verify --summary` (`src/fusionmind/cli.py:23–27`); в дашборде её вызывает `dashboard/backend/tamper.py` (ветка `feature/m6-dashboard`) |

## 5. Что должен подтвердить Санжар

1. Строку из раздела 1 (или запасную).
2. Что слово «fair» его устраивает как описание замысла.
3. Фразу про «AI» в ответах жюри: она разрешена правилами только после оценки на новых случаях; до этого мы говорим, что оценка запланирована.
