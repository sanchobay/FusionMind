# Impact: check first, then trust claims about AI tuning

Status: draft for the team (proposed text, not an approved project statement). No result of the project is stated here.

## English (≈180 words)

Feedback controllers of the kind we tune sit in drones, kilns and furnaces, and medical infusion pumps [source needed].
Claims that a new, often AI-based, method tunes such a controller "better" are easy to make and hard to check: a
comparison can be tilted without any false number, by giving one method more tries, by scoring it on the cases it was
tuned on, or by reporting only its luckiest run.

FusionMind is a judge for such claims. It runs both methods under the same budget, scores them on separate cases,
fixes the seed and the decision rule in advance, and answers with one of four outcomes, "unclear" included. Every
saved run carries SHA-256 fingerprints, so a changed byte is detected.

The idea we propose as a habit: **check first, then trust claims about AI.** The project does not show that one
method is superior; it checks whether a comparison was fair.

In education, a student can plug in their own tuning method through the open bench and get the same rules, a
labelled practice report and a check certificate.

## Русский (для слайдов)

Регуляторы такого типа стоят в дронах, печах и медицинских помпах [нужен источник]. Заявление «наш ИИ настраивает
лучше» легко подогнать: дать одному методу больше попыток, проверить на тех же случаях, на которых настраивали,
или показать только самый удачный запуск. FusionMind — судья для таких заявлений: равный бюджет, раздельные случаи,
правила и сид фиксируются заранее, четыре исхода (включая «неясно»), отпечатки SHA-256 у каждого прогона.
Принцип: **сначала проверь, потом верь заявлениям про ИИ.** Мы не доказываем превосходство метода, а проверяем
честность сравнения. Студент может подключить свой метод и получить честный отчёт и сертификат проверки.

## Ready-made paragraphs

- **Slide (one line):** Check first, then trust claims about AI: a judge that catches rigged comparisons of controller tuning.
- **QR site (under the main line):** Claims that a method tunes a controller better are easy to tilt. Try it in the
  lab: rig a comparison, then watch the judge catch it.
- **README (under "In one minute"):** Why it matters: comparisons of tuning methods are easy to tilt without a single
  false number. FusionMind checks whether a comparison was fair; it does not decide which method is superior.

Where to put them: the slide line into the closing slide of the deck; the QR-site paragraph into
`wispo-materials/v4/_tools/build_site.py` (`STANDS` or a new line under the main line), then rebuild and deploy;
the README paragraph after the link table.
