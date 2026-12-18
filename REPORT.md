# Does a self-trained small model teach better?

Notes from a home lab, December 2026. Not peer reviewed. Experiments were designed, run and written up
by AI coding agents under rules set by a human owner ([who did what](README.md#who-did-what)).
The Polish notes are the primary record: [WNIOSKI.md](WNIOSKI.md) for conclusions, `eksperymenty/` for
cards and results. Numbers below are in percentage points of tasks solved unless stated otherwise.

## 1. The question

Take a small code model. Let it attempt tasks, keep the attempts that a program verifies, and fine-tune
on them. The tuned model is better. Is it also a better *teacher*: does a fresh student trained on its
verified attempts beat a fresh student trained on the base model's verified attempts, when both get the
same budget? And if so, does the advantage grow from one generation to the next?

The project expected a gain in the first generation and a plateau after it, and wrote that down before
starting.

## 2. Setup

The base model M0 is Qwen2.5-Coder-1.5B-Instruct in 4 bits. All training is LoRA. Every student starts
from M0, so the only thing a generation changes is the author of the training data.

A task asks for one short C# method. A sandboxed checker compiles the answer and runs it on hidden
tests. A teacher gets four attempts per task at temperature 0.8, and the first passing attempt becomes
a training example.

| Variant | Trained on | Role |
|---|---|---|
| G1 | verified attempts of M0 on pool A | the improved teacher |
| U0 | verified attempts of M0 on pool B | student of the base model |
| U1 | verified attempts of G1 on pool B | student of the improved teacher |
| D | verified attempts of M0 on pools A and B, twice the steps | one long round with the budget of two |
| W | reference solutions for pool B (from E07 on: solutions of a 14B model) | "upper bound" control |

The project question is U1 − U0. The compounding question is U1 − D. Each experiment card fixed its
decision rule in advance. From E04 on the rule was a threshold of 3 points. In the ten-line experiments
an interval that lies wholly inside ±3 counts as "an effect of 3 points or more is excluded".

A line is an independent replication: its own task pools, its own G1, its own students. In the
ten-line experiments each student variant is trained three times per line and averaged.

## 3. What happened, in order

**A false start (E00 to E02).** The first task was "what does this program print". The model cannot
execute a program in its head (18.5% without reasoning, 27.8% with), and self-training on its lucky
hits changed nothing. On 15 December the project was closed as a negative result, then reopened with a
different task. A card on training settings
(E03a) showed that the learning rate used so far, 1e-4, was too high for this model and library: on 90
tasks it gave 61 solved against 89 at 1e-5. The early negatives therefore hold only for that setting.

**The first positive result (E03).** With "write a method" tasks and hidden tests, one round of
self-training lifted M0 from 63.1% to 79.0% on a frozen 540-task test (+15.9, three seeds: +16.1,
+15.9, +15.6), and by 11.3 on task templates absent from training. The control without the verifier
ended at 59.5%, below M0. The verifier is what carries the information.

**The main question, three times (E04, E05, E06).** E04 measured U1 − U0 at +4.0 (seeds +0.9, +3.5,
+7.4). E05 repeated it with new seeds, new pools and a new test: +6.1 (+5.2, +5.7, +7.4). Six seeds out
of six were positive. Then E06 retrained the E05 students on the *same data* with different training
seeds, and the advantage fell to +1.2 (+2.5, +1.0, +0.1). Training noise alone gives a single student a
standard deviation of 1.4 to 2.0 points. The three E05 differences had agreed more closely than that
noise allows, which should have been a warning.

**Ten independent lines (RP10).** With ten lines and three trainings per variant:

| Model | Whole test | Known task types | Held-out task types |
|---|---:|---:|---:|
| M0 | 60.37% | 64.17% | 52.78% |
| G1 | 76.37% | 84.36% | 60.39% |
| U0 | 77.35% | 84.68% | 62.69% |
| U1 | 79.96% | 89.74% | 60.39% |
| D | 79.25% | 87.54% | 62.67% |
| W | 79.98% | 96.67% | 46.61% |

U1 − U0 is +2.61 (95% interval over lines 1.31 to 3.91, nine lines of ten positive): a small positive
effect below the threshold. It is +5.06 (3.37 to 6.76) on known task types and −2.30 (−4.66 to +0.07)
on held-out ones. U1 − D is +0.71 (−0.43 to +1.85), so an effect of 3 points is excluded.

**Public exams (RP01, RP06, RP07, RP08).** On HumanEval in C# (158 tasks, M0 at 55.1%) the E05 students
gained 2.3 and 1.7 points, and students from later trainings gained 3.0 to 6.7. On MBPP in C# (360
tasks, M0 at 57.8%) the E05 students lost 0.6 and 2.6. The improved teacher showed no advantage on
either. On the way we hit a fault in the C# test translations: assertions compare lists and
dictionaries with `Equals`, which for these types tests identity, so correct answers fail. In the
dataset revision we used this affects 45 of 158 HumanEval tasks. After changing the comparison, 1,186
previously rejected answers passed (summed over models and reruns) and none that had passed was rejected. The fault was reported
upstream in May 2023 ([MultiPL-E issue 71](https://github.com/nuprl/MultiPL-E/issues/71), closed in
January 2026). We only measured its effect on one dataset revision.

**Diverse tasks, more tasks (E07, E08, E09).** If the narrow material was the limit, 4,970 diverse
tasks should help. They did not, to the extent we asked about: diverse against template material on the
public exams +0.46 (−0.41 to +1.32); U1 − U0 on a 500-task test from the diverse source +0.46 (−0.62 to
+1.54); U1 − D −0.14 (−1.10 to +0.82). All three exclude a 3-point effect. The exam total hides two
opposite moves: every E07 student variant gained on HumanEval and lost on MBPP against M0, so one exam
alone would have given the wrong picture. The teacher result holds for the diverse test only. On the
old template test the same new students differ by +2.60 (−0.85 to +6.05), which settles nothing.

3.3 times more verified examples and steps gave +0.84 on the public exams (E08).

A student of a 14B model (distillation, not self-training) did better: +3.05 over U0 on the diverse
test, positive in ten lines of ten. This comparison is descriptive. That student saw more tasks, and
the 14B model also decided which tasks were admitted.

**Feedback from the judge (E10).** If self-training cannot add new skills, maybe the judge's error
message can. On 337 tasks that M0 had failed four times, four fresh attempts solved 34.1%. Four
attempts shown the failed code solved 16.3%, and shown the code with the judge's message 25.8% (−8.3
against fresh attempts, interval −14.5 to −2.4). In 28% of answers the model copies the code it was
shown (found after seeing the results). This had been measured before on the same model (section 6). We had not searched first.

## 4. What we take from it

1. **Self-training with a verifier sharpens what the model can sometimes do.** The biggest gains are on
   task types the base model solved rarely (7% rising to 81–88%). A type it almost never solved in four
   attempts stays at 0–8%.
2. **The improved teacher is more confident, not much more capable.** On 4,500 diverse tasks G1 solves
   312 more than M0 on the first attempt and only 70 more within four attempts. A better first try does
   not mean many more tasks with a usable example.
3. **The teacher advantage is small and local.** About 2.6 points on template tasks, all of it on known
   task types, and about half a point with diverse tasks scored on a diverse test.
4. **No sign that rounds compound at equal budget.** Two rounds against one long round: +0.7 and −0.1.
   Both exclude 3 points and allow a smaller effect. On known task types two rounds lead by 2.2 (1.1 to
   3.3), below the threshold. A third generation (RP05, three lines) gained 3.6 over the second, but
   only 0.9 of that came from the extra round.
5. **Training on reference solutions hurts away from home.** W is best on known task types (94–97%) and
   falls below the base model on held-out types (39–47% against 53%), on HumanEval and on MBPP.
6. **Coding habits pass from teacher to student.** A U1 student writes the same code skeleton as its
   own teacher on 50.9% of known tasks, and as a teacher from another line on 33.6%. The difference is
   positive in ten lines of ten. The prediction was written down before the results were opened.
7. **A second round can amplify a mistake.** On one held-out template (second largest distinct value)
   students forget to sort: 32% of U0 answers, 63% of U1 answers. None of the solutions to array tasks
   they trained on contained sorting, so the error was not copied from the data. Mixing in diverse
   tasks did not fix it (E09). This was found after seeing the results and is an example, not a rule:
   in E06 the drop sat in other templates.
8. **Choosing the "most natural" correct attempt does not help** (RP11: +0.55 against the least natural,
   −0.23 against random). It changes how the code looks, not how often it is right.

## 5. What we learned about method

- **Check that the model learns from good data before studying self-training.** Three experiments ran
  with a broken learning rate because nobody trained on reference solutions first.
- **Agreement across seeds can be luck when each seed is one training.** A spread smaller than the known
  noise of one measurement is a warning. Measure training noise separately, and report a result after
  the trainings have been repeated.
- **Tasks from one template are not independent observations.** Nine held-out templates of 20 tasks are
  nine observations. Check every group conclusion by leaving out each template in turn.
- **Measure the judge with a stricter judge.** Wider tests showed where the twelve hidden tests let
  wrong answers through (0.8–1.4% of self-training examples), and it was not where we expected.
- **Use more than one outside exam.** HumanEval and MBPP moved in opposite directions.
- **A review by another model before the first run pays off.** In E02 and E03 it found an error that
  would have invalidated part of the result. Some remarks are wrong, so each is checked in the code.
- **Search the literature before writing the card.** E10 cost a night to rediscover a published result.

## 6. Related work we opened

We cite only what someone on the project opened at the source, and only the passages checked.

- Self-training on program-verified code is known: Haluptzok et al. (arXiv 2207.14502), ReST-EM (Singh
  et al., arXiv 2312.06585). In ReST-EM on APPS most of the gain came in the first round and later
  rounds made results worse.
- Comparing several rounds with one round at equal budget has a precedent in V-STaR (Hosseini et al.,
  arXiv 2402.06457).
- Comparing an older and a newer teacher from the same starting point at equal budget is rare: 4 of 26
  papers that claim a better improvement mechanism do it (Chen et al., arXiv 2610.27610).
- The E10 result on the same model: Verma (arXiv 2607.26117), Qwen2.5-Coder 1.5B on MBPP+, where fresh
  attempts beat attempts shown the failed code, with or without the test result. In our data the
  message helps against the bare code (+9.5). In his it does not.
- Test feedback without the failed code also loses to fresh attempts (İşcan, arXiv 2606.31511).
- A teacher's own score is not a direct measure of how well it teaches (Hu et al., arXiv 2605.26872,
  on choosing answers for a given student).

## 7. Limits

- One model family and size, one language, tasks of one method, LoRA with one configuration.
- In E04 and E05 the U1 student received up to 8.1% more answer tokens in training than U0. From RP10
  on, U0 and U1 get identical token budgets.
- Intervals over lines treat the templates and the test questions as fixed. With templates resampled
  too, the RP10 interval for U1 − U0 is −1.3 to +6.3.
- Lines share part of their tasks (22.6% on average in RP10, 34.65% in E07).
- The diverse test and the public exams were looked at during the project. They are not fresh for any
  future claim.
- E10 has one seed, and batch sizes varied after out-of-memory failures.
- Analyses marked "after seeing the results" in the notes are descriptive.

## 8. Open questions

- Does the teacher advantage depend on the number of attempts? With one attempt the improved teacher
  yields 10% more examples than the base model, with four attempts 2% more. A 2×2 experiment (teacher ×
  attempt limit) was proposed in a review and has not been run.
- Why do all students lose on MBPP and gain on HumanEval?
- Why does a student trained on reference solutions transfer worse than a self-trained one: the style
  of the solutions, or the absence of tasks the model cannot solve?
- Does any of this hold for another model family or for tasks longer than one method?
