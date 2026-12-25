# Which model got better?

[Overview](../README.md) · [Po polsku](../README.pl.md#jak-odczytać-trzy-wyniki) · [Full report](../REPORT.md) · [Polish conclusions](../WNIOSKI.md)

Three comparisons tell different parts of the story. Start with the one that matches your question.

1. [Does one round help the student?](#one-round) Compare a trained model with its starting point.
2. [Does the next student learn more?](#changing-the-teacher) Keep the student’s starting point fixed and change who writes the examples.
3. [Would a single longer round do as well?](#splitting-the-budget) Count the cost of preparing the teacher too.

Each percentage is the share of tasks solved. Differences are in percentage points.
The original plans and results are in Polish. Look for *karta* (the plan), *wynik* or *wyniki*
(results) and *odstępstwa* (deviations from the plan).

## One round

**E03 asks how much the student learned.** The base model, M0, wrote short C# methods.
For each training task the program could accept an answer that passed hidden tests.
The student, SW, trained on the accepted answers. BW, the unchecked comparison, received
the same number of tasks, sampled from the full pool, with the first attempt on each.

The test had 540 tasks. M0 solved 63.1%. Across three seeds, SW averaged 79.0% and BW 59.5%.
The reported gain of SW over M0 was **+15.9**. The 95% interval from resampling test tasks
was +12.5 to +19.3. On the 180 questions from held-out templates, the gain was +11.3.

Selection changes two things at once. The answers are correct under the judge, and the tasks
are ones the model could solve at least once. This comparison alone cannot separate those effects.

[E03 design](../eksperymenty/E03-pisanie-kodu/karta.md#warianty) · [E03 results and caveats](../eksperymenty/E03-pisanie-kodu/karta.md#rozstrzygnięcie)

## Changing the teacher

**RP10 asks who provides better examples.** This experiment uses a different test. It has its own
base score of 60.37%. Keep the E03 scores on their own test.

- **G1** learns from the base model’s verified answers on task pool A.
- **U0** learns from the base model’s verified answers on pool B.
- **U1** learns from G1’s verified answers on that same pool B.

Each student starts from the base model. The two teachers can solve different subsets of B.
The measured comparison is U1 against U0. Both students have the same training budget.

One line contains its own task pools, a G1 teacher and three trainings per student variant.
First average each variant’s three results within the line. Then take the difference inside that line.
The experiment has **ten** such differences. Its 95% intervals across lines keep the test templates fixed.

- **Overall**, U1 averaged 79.96% and U0 averaged 77.35%. The difference was **+2.61**
  (+1.31 to +3.91). U1 won in nine of the ten lines.
- **On the 27 familiar templates**, the difference was **+5.06** (+3.37 to +6.76).
  These were fresh questions from task types used in training.
- **On the nine held-out templates**, it was **−2.30** (−4.66 to +0.07).
  Resampling whole held-out templates gave a wider interval of −9.81 to +2.37.

The last two comparisons are secondary. The overall score gives two thirds of the weight to
familiar types. The results file also explores different weights. That analysis came after the run.

[Study plan](../eksperymenty/RP10-niezalezne-linie/karta.md) · [All ten lines](../eksperymenty/RP10-niezalezne-linie/wyniki.md#wszystkie-linie) · [Later analysis of the task mix](../eksperymenty/RP10-niezalezne-linie/wyniki.md#jak-wynik-zależy-od-udziału-znanych-zadań)

### Why the main answer is still open

The RP10 plan required all three conditions for an advantage. The mean had to reach three
points, exceed the standard deviation of the line differences and have a 95% interval above zero.
The observed +2.61 clears the last two conditions but falls short of three. Its interval still
includes three. A small positive average and an unresolved threshold can therefore coexist.

[Original decision rule](../eksperymenty/RP10-niezalezne-linie/karta.md) · [Recorded decisions](../eksperymenty/RP10-niezalezne-linie/wyniki.md#rozstrzygnięcia-według-zlecenia)

## Splitting the budget

For the second main RP10 comparison, keep U1 and change the reference to **D**.
The two-round path spends 120 training steps on G1 and 120 on U1. D learns directly
from the base model’s answers on both pools for 240 steps.

On the full test, U1 averaged 79.96% and D averaged 79.25%. At the same nominal line budget,
the difference of **+0.71** has a 95% interval across lines of −0.43 to +1.85.
The whole interval fits between −3 and +3. That rules out a difference of three points
in either direction under this design. Smaller effects remain possible. Elapsed time is a separate measurement.

[Budget and measurement](../eksperymenty/RP10-niezalezne-linie/karta.md#trening-generowanie-i-pomiar) · [Results and timing](../eksperymenty/RP10-niezalezne-linie/wyniki.md)

## Why repeat training?

E05 measured a teacher advantage of +6.1. E06 reused the data and repeated the student training
twice for each of the three pools. In the new trainings the mean advantage fell to +1.2.
The choice of training seed mattered. The RP10 results report variation within a line
and variation between lines separately.

[E05 result](../eksperymenty/E05-powtorka-uczen-nauczyciel/karta.md#wynik) · [E06 repeats](../eksperymenty/E06-powtorzenia-treningu/karta.md#wynik)

## Changing the tasks

E07 tested a more diverse set of tasks. On its 500-question test R, the U1 advantage over U0
was **+0.46**, with a 95% interval across lines of −0.62 to +1.54.
E08 changed the amount of data and training together. With 3.31 times as many verified examples,
X4 gained **+0.84** over U0 on the combined external exam (158 HumanEval and 360 MBPP tasks).
The 95% interval across questions was +0.045 to +1.634. Seven of ten lines improved.
The plan required a gain of at least three points and at least eight positive lines.

[E07 plan](../eksperymenty/E07-roznorodne-zadania/karta.md) · [E07 results](../eksperymenty/E07-roznorodne-zadania/wyniki.md) · [E08 plan](../eksperymenty/E08-ile-zadan/karta.md) · [E08 results](../eksperymenty/E08-ile-zadan/wyniki.md)

## Counting tasks

E10 selected 337 tasks on which the base model had already failed four times. Each condition
got four further attempts per task. The judge counted a task as solved if at least one attempt passed.

Fresh attempts solved **115 tasks** with 168 passing attempts. Showing the failed code and the
judge’s message produced 171 passing attempts but solved **87 tasks**. Several correct answers
to one task still count as one solved task. The reported difference in task coverage was
−8.31 points, with a 95% interval of −14.54 to −2.37.

[E10 conditions](../eksperymenty/E10-poprawianie-bledu/karta.md#zadania-i-warianty) · [Counts and limits](../eksperymenty/E10-poprawianie-bledu/karta.md#wynik)

## Scope of the evidence

These comparisons concern one base model, one language and short methods.
The public cards, code and aggregate results let you check the questions, comparisons and decisions.
Model weights, adapters and raw answers are outside the repository. The English text summarises
the Polish record.

[Limits](../README.md#limits) · [Project rules](../KONSTYTUCJA.md) · [Journal](../dziennik.md) · [Who did what](../README.md#who-did-what)
