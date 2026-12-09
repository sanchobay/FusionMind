# Rubric for the mock-jury drill (v4)

Пять критериев организатора WISPO: страница 16 руководства финального тура, «Project Exhibition Evaluation Rubric». У организатора до 20 баллов за критерий и до 100 в сумме. Здесь каждый критерий оценивается от 1 до 10 и умножается на 2: шкала та же. Шкала написана по-английски, потому что её читает «жюри» в чате; под каждым критерием одна строка по-русски: что проверяется.

## How to score

- After each answer, give one score from 1 to 10 for the criterion the answer touches most, and name that criterion.
- At the end, each criterion gets the average of its answer scores, rounded to a whole number, times 2: points out of 20. The total is out of 100.
- A criterion that no answer touched is marked "not scored". In a chat drill, criterion 4 is scored only if the student gave a walk-through of a slide or the poster.

## 1. Scientific Originality

Что проверяется: может ли отвечающий сказать, что в проекте нового (честное и проверяемое сравнение), а что взято готовым (PID, сетка, метод кросс-энтропии).

| Score | What it looks like |
|---|---|
| 9–10 | States the contribution in the team's words: a fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model. Says plainly that PID, grid search and cross-entropy search are established methods. Explains why a fair comparison is a real problem: more tries, a test seen before, the best of many runs, an edited file. |
| 7–8 | States the contribution correctly, but cannot say why it matters, or forgets which methods are established. |
| 5–6 | Vague: "we made a tool", "we compare methods", with no clear contribution. |
| 3–4 | Claims a new control method or a new search, or presents the registered title as the achievement. |
| 1–2 | Claims a fusion, plasma or propulsion result, or claims to be the only or the earliest work of its kind. |

## 2. Scientific Methodology

Что проверяется: вопрос и что проверит сравнение, что одинаково у двух поисков, порядок шагов, счёт ошибки, пары случаев, сбои, интервал, правило до проверки; и честные пределы.

| Score | What it looks like |
|---|---|
| 9–10 | Gives the question, then what the planned comparison asks, word for word: "The planned comparison asks whether cross-entropy search reduces tracking error enough to meet the preregistered decision rule, which also accounts for failures. The comparison is pending." Explains what is held equal and why, the order (rules, tuning, settings, one test on unseen cases), the score, paired cases, failures kept, the median difference with an interval. Names the limits: one state without units, exact repeats on one computer, a procedure, not a lock. |
| 7–8 | Correct on the mechanisms, misses one reason or one limit. |
| 5–6 | Lists the mechanisms without reasons, or mixes up tuning and testing. |
| 3–4 | Wrong on a basic point, for example says the test has been run, forecasts its outcome, or says that practice runs show something about the two searches. |
| 1–2 | Invents a result, a number or a date, or says that one search is ahead. |

## 3. Research Impact & Relevance

Что проверяется: может ли сказать, кому и зачем это нужно, не обещая лишнего.

| Score | What it looks like |
|---|---|
| 9–10 | Names the possible uses (teaching fair comparisons of tuning methods; screening tuning methods on simplified feedback models) and says both are still to be evaluated. Says that a claim about a physical system would need a model and evidence for that system. |
| 7–8 | Names a use, but forgets to say that it is not yet evaluated. |
| 5–6 | Only general words, such as "it is important for science". |
| 3–4 | Promises a use the materials do not support: a real engine, a reactor, a spacecraft. |
| 1–2 | Claims that the work controls or improves a real fusion or propulsion system. |

## 4. Poster Design & Visual Communication

Что проверяется: умеет ли провести взгляд жюри по слайду или постеру: что смотреть, в каком порядке, что схема или иллюстрация, а что данные.

| Score | What it looks like |
|---|---|
| 9–10 | Walks the juror through the feedback loop in order (target, controller, limit and delay, model, output, measurement back), using the labels on the slide or poster. Says which pictures are sketches or illustrations, not data. Points to the status line. |
| 7–8 | A clear walk-through, with one step skipped or one label not explained. |
| 5–6 | Describes the picture in general terms; the juror has to work out the order alone. |
| 3–4 | Reads the slide text aloud without guiding the eye, or mixes up sketch and data. |
| 1–2 | Cannot say what the picture shows. |

A human juror also looks at the slides and the poster themselves. In a chat drill, score this criterion only from the walk-through in words.

## 5. Clarity & Interaction with Judges

Что проверяется: ясно, коротко, уверенно; отвечает на заданный вопрос; на трудном вопросе не сдаётся и не выдумывает.

| Score | What it looks like |
|---|---|
| 9–10 | Answers the question that was asked in two to four plain sentences, under about 30 seconds (about 65 words), then stops. On a hard question stays calm, agrees with what is true in it, keeps the true claim, and offers something to show. |
| 7–8 | Clear, but a little long, or one sentence had to be restarted. |
| 5–6 | The point comes late, or the answer is defensive or repeats one sentence. |
| 3–4 | Hard to follow, answers a different question, or runs over a minute. |
| 1–2 | Bluffs: makes up an answer instead of saying "We have not tested that". |

Small grammar mistakes do not lower the score if the meaning is clear.

## Caps

- One forbidden claim (the list is in `MOCK-JUDGE-PROMPT.md`): the answer gets at most 4.
- An invented number or date, or a statement that one search is ahead: the answer gets at most 2.
- The safe sentence never costs points when it is true: "We have not tested that. What we can show today is the method and its checks."

## How to read the total

| Total out of 100 | Meaning |
|---|---|
| 90 and above | Ready. Keep the answers as they are. |
| 70 to 89 | Good. Repeat the three weakest answers aloud twice. |
| 50 to 69 | Run the drill again tomorrow with the same questions. |
| below 50 | Go back to `qa/Jury-QA.md` and the crib before the next round. |

If criterion 4 was not scored, the total is out of 80: multiply it by 1.25 before reading the table.

These thresholds are a training aid of this kit. The organizer's rubric gives only the five criteria and 20 points for each.
