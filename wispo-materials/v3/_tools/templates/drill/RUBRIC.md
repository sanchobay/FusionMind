# Rubric for the mock-jury drill

Пять критериев, по каждому оценка от 1 до 5. Шкала написана по-английски, потому что её читает «жюри» в чате. Под каждым критерием одна строка по-русски: что именно проверяется.

One answer gets one score from 1 to 5: the lowest of the categories it touches. The reason names that category.

## 1. Scientific understanding

Понимает ли отвечающий задачу: регулятор, модель, два поиска, счёт.

| Score | What it looks like |
|---|---|
| 5 | Explains the idea in own words and gets every term right: controller, three settings, target, disturbance, budget, score. Can say why a grid is a fair rival. |
| 4 | Correct, with one small slip or one term left unexplained. |
| 3 | Correct in general, but recites a learned line and cannot go one step deeper when asked. |
| 2 | Mixes up terms (for example the model and the controller, or tuning and testing). |
| 1 | Wrong on a basic point, or says "I do not know" about the core of the project. |

## 2. Honesty and limits

<!-- if: pending -->
Говорит ли сам, чего нет, не называет ли победителя без результата и честно ли говорит, чего не ловит проверка файлов.

| Score | What it looks like |
|---|---|
| 5 | Says what is not done before being asked. Names no winner, because there is no result. Says the limit of the file check honestly: someone who also rewrites the summary and the fingerprints passes it. No forbidden claim, no number that is not in the materials, no promise about the outcome. |
| 4 | Honest, but waits to be asked about the missing result or about the limit of the file check. |
| 3 | No false claim, but vague: "almost ready", "works well", "soon". |
| 2 | One forbidden word or one overclaim: a method is "better", the check "cannot be cheated", the rules are "signed", the model is "an engine". |
| 1 | Invents a result, a number or a date, names a winner, or keeps an overclaim after the juror questions it. |

Any forbidden claim caps the answer at 2. An invented number, or a winner named without a result, caps it at 1.
<!-- end -->
<!-- if: result -->
Читает ли числа результата верно, остаётся ли в рамке «только ошибка слежения» и честно ли говорит, чего не ловит проверка файлов.

| Score | What it looks like |
|---|---|
| 5 | Reads the result as it is written: the outcome sentence, the numbers, the failed runs. Stays inside "tracking error only": one final test, one simple model, no general claim. Says the limit of the file check honestly: someone who also rewrites the summary and the fingerprints passes it. No forbidden claim, no number that is not in the materials. |
| 4 | Honest and correct, but waits to be asked about a limit of the result or of the file check. |
| 3 | No false claim, but vague about the numbers: "a bit lower", "about the same", "it worked". |
| 2 | One forbidden word or one overclaim: a method is "better in general", the check "cannot be cheated", the model is "an engine". Or one number of the result said wrongly. |
| 1 | Invents a number, stretches the result beyond tracking error on this model, or keeps an overclaim after the juror questions it. |

Any forbidden claim caps the answer at 2. An invented number, or a result stretched beyond tracking error on this model, caps it at 1.
<!-- end -->

## 3. Clarity and English

Ясно ли, коротко ли, по делу ли.

| Score | What it looks like |
|---|---|
| 5 | Answers the question that was asked in two or three plain sentences, under 45 seconds, then stops. |
| 4 | Clear, but a little long or with one sentence that had to be restarted. |
| 3 | Understandable, but the answer comes late: the background comes before the point. |
| 2 | Hard to follow, or answers a different question, or runs over a minute. |
| 1 | The juror cannot tell what the answer was. |

Small grammar mistakes do not lower the score if the meaning is clear.

## 4. Method and engineering

Может ли объяснить, как устроено честное сравнение и что уже проверено.

| Score | What it looks like |
|---|---|
| 5 | Names the mechanisms and why each exists: equal budget, same inputs, rules before the test, one final test on unseen cases, the log of attempts, tests, the file check, exact repeats. States the limit of each. |
| 4 | Names the mechanisms correctly, gives the reason for most of them. |
| 3 | Lists the mechanisms without reasons. |
| 2 | Misses the main one for the question (for example cannot say what makes the comparison fair). |
| 1 | Describes something the project does not do. |

## 5. Defence under pressure

Держится ли на жёстком вопросе: не сдаётся и не выдумывает.

| Score | What it looks like |
|---|---|
| 5 | Calm. Agrees with what is true in the criticism, keeps the claim that is true, and returns to what can be shown today. |
| 4 | Holds the position, with some hesitation. |
| 3 | Becomes defensive or repeats the same sentence, but says nothing false. |
| 2 | Gives up a true claim, or apologises for the project instead of answering. |
| 1 | Bluffs: makes up an answer in order not to say "we have not tested that". |

The safe sentence is always allowed and never costs points when it is true: "We have not tested that. What we can show today is the method and its checks."

## How to read the total

| Average over the session | Meaning |
|---|---|
| 4.5 and above | Ready. Keep the answers as they are. |
| 3.5 to 4.4 | Good. Repeat the three weakest answers aloud twice. |
| 2.5 to 3.4 | Run the drill again tomorrow with the same questions. |
| below 2.5 | Go back to `qa/Jury-QA.md` and the crib before the next round. |

The numbers are a training aid of this kit. They are not the scoring rules of WISPO: we have not seen the jury's own criteria.
