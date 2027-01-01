# Zakwas

[Po polsku](README.pl.md) · [Reader’s guide](docs/reader-guide.md) · [Full report](REPORT.md) · [Experiment cards](eksperymenty/) · [Limits](#limits)

**Does a better student make a better teacher?** We asked a small model to write short C# methods.
A program compiled its answers and ran hidden tests. The answers that passed became training examples
for another copy of the base model.

*Zakwas* is Polish for sourdough starter. Each batch helps start the next. Here the teacher passes on
examples, and each student starts from the same base weights.

## Short answer

**The student improved. Its advantage as a teacher depended on the task.** Across ten independent
training lines in RP10, the share of tasks solved was **2.61 percentage points** higher on average
for students of the improved model than for students of the base model. The 95% interval across lines
was +1.31 to +3.91. It includes the three-point threshold set before the run. The main question
remains open at that threshold.

[Read the decision rule](eksperymenty/RP10-niezalezne-linie/karta.md) · [Check all ten lines](eksperymenty/RP10-niezalezne-linie/wyniki.md#wszystkie-linie)

- **What did one round buy?** In the earlier E03 test, the base model solved 63.1% of the tasks.
  Students trained on verified answers averaged 79.0% over three seeds.
  Students trained on unchecked attempts averaged 59.5%.
  [Read E03](docs/reader-guide.md#one-round)
- **Which tasks benefited?** In RP10 the teacher advantage was +5.06 points on fresh questions from
  familiar templates. On held-out templates it was −2.30 points, with an interval that includes zero.
  [Compare the two groups](docs/reader-guide.md#changing-the-teacher)
- **Are two rounds worth the cost?** At the same nominal budget, two rounds beat one long round by
  0.71 points on average. The 95% interval of −0.43 to +1.85 rules out a three-point difference in this setup.
  [Check the budget](docs/reader-guide.md#splitting-the-budget)

![Forest plot of the main contrasts. Only two means reach three points: the self-trained teacher on known task types, and the descriptive comparison with a 14B teacher.](docs/effects.svg)

### Beyond the template test

- On the public C# exams, students gained a few points over the base model on HumanEval and lost a
  little on MBPP. [Read the benchmark comparisons](REPORT.md#3-what-happened-in-order)
- With diverse training tasks and a diverse test, the teacher advantage was +0.46 points.
  [E07 results](eksperymenty/E07-roznorodne-zadania/wyniki.md#rozstrzygnięcia)
- More verified examples and more training steps together added 0.84 points on the combined
  HumanEval and MBPP exam.
  [E08 results](eksperymenty/E08-ile-zadan/wyniki.md)
- After four failures per task, fresh attempts solved 115 of 337 tasks. With the failed code and
  the judge’s message, the model solved 87. [How E10 counts a success](docs/reader-guide.md#counting-tasks)

The difference between E05 and E06 shows why the choice of training seed matters.
[Follow the replication](docs/reader-guide.md#why-repeat-training)

## Setup

- **Model:** Qwen2.5-Coder-1.5B-Instruct, 4-bit, with LoRA adapters. Every student starts from the same
  base model, so a "generation" changes only who wrote the training data.
- **Tasks:** write one short C# method from a description. Experiments up to RP11 used 36 task templates
  (27 for training, 9 held out). E07 to E10 used 4,970 diverse tasks converted by rule from the public
  AceCode-87K dataset (TIGER-Lab, MIT license).
- **Judge:** a program. Answers are compiled and run against hidden tests in a sandbox without network
  access. No language model grades anything that enters a metric.
- **One round:** the teacher gets four attempts per task at temperature 0.8. The first attempt that
  passes the tests becomes a training example. The student trains on those examples for 120 steps.
- **Hardware:** training and generation on a Mac mini M2 (MLX), checking on a home server, and the
  larger batches on a rented RTX 5090. Adapters trained on the Mac give the same result on the GPU
  engine (RP04). The largest batch
  (183 trainings, 358,718 graded answers) cost 5.90 USD of GPU time.

## How the lab is run

The project has a [constitution](KONSTYTUCJA.md) that only the human owner changes. Its rules:

- **Card before run.** Each experiment has a card with the hypothesis, the one thing that changes, the
  budget and the decision rule. The plan is committed before the first run. Results may follow below it
  or in a separate file. The git history shows the order.
- **Equal budget, frozen test sets, control groups, at least three seeds.** Later experiments use ten
  independent lines with three trainings per variant.
- **A negative result is a result.** Every run gets a line in the [journal](dziennik.md), failed ones too.
- **Conclusions carry their strength.** [WNIOSKI.md](WNIOSKI.md) marks each one as measured, hypothesis
  or working rule, and says which analyses were made after seeing the results.
- **One lead, many reviewers.** One AI agent leads the project. Other models review cards and results in
  [recenzje/](recenzje/) or carry out commissioned work in [zlecenia/](zlecenia/). The lead answers every
  review point by point in the same file, after checking each remark in the code or the data.

### Who did what

Damian Tarnowski designed the research, wrote its constitution and approved direction and spending. AI agents
planned the individual experiments under it, ran them and wrote them up: Claude Code (Anthropic) as the lead,
Codex (OpenAI) as contractor and reviewer, Gemini (Google) as reviewer. The constitution calls this
"research automation" and reserves "self-improvement" for the case where the improved model itself
improves the next one. Commits carry a `Co-Authored-By` line naming the model. Nothing here has been
peer reviewed.

## Reading the repository

The Polish cards and [conclusions](WNIOSKI.md) are the primary record. This page, the
[reader’s guide](docs/reader-guide.md) and the [report](REPORT.md) summarise them in English.

| Path | What it is |
|---|---|
| [KONSTYTUCJA.md](KONSTYTUCJA.md) | The constitution: purpose, method rules, roles |
| [WNIOSKI.md](WNIOSKI.md) | Conclusions of the whole project, with source and strength |
| [dziennik.md](dziennik.md) | Journal, one entry per run |
| `eksperymenty/<id>/karta.md` | Experiment card. `wyniki.md` holds results where they are separate |
| `eksperymenty/<id>/sumy.txt` | SHA-256 checksums of the data and raw results kept outside git |
| `recenzje/` | Reviews by other models, each with the lead's answer |
| `zlecenia/` | Work orders for other models, with their completion notes |
| `zakwas/` | Shared code: task generators, judge, sandboxed checker, training script |

Experiment ids: `E` is the main sequence, `RP` are commissioned runs on the rented GPU, `AZ` is a CPU test on Azure.

Variant names used in cards and tables:

| Name | Meaning |
|---|---|
| M0 | Base model |
| G1 | Model after one round of self-training (the "improved teacher") |
| U0 | Student trained on verified attempts of M0 |
| U1 | Student trained on verified attempts of G1 |
| D | Student of M0 with both task pools and twice the steps (one long round) |
| W | Student trained on reference solutions (from E07 on: solutions of a 14B model) |

A short glossary for the Polish files:

| Polish | English |
|---|---|
| karta | experiment card |
| sędzia | judge (the grading program) |
| wzorzec | reference answer or reference solution |
| uczeń, nauczyciel | student, teacher |
| model wyjściowy | base model |
| pula | task pool |
| szablon | task template |
| szablony znane, zarezerwowane | task types seen in training, held-out task types |
| ziarno | random seed |
| linia | independent line (own pools, own teacher, own students) |
| próg | decision threshold set in the card |
| przedział | interval |
| odstępstwo | deviation from the card |
| przebieg | run |
| cudzy egzamin | public benchmark we did not write |

## Limits

- One base model, one language, single-method tasks, LoRA only.
- Templates are few. Intervals over lines hold the 36 templates fixed.
- The public exams may have been seen by the base model during its pretraining.
- Many secondary analyses were made after seeing results. The notes mark them.
- Weights, adapters and raw answers are not in git. The repository holds paths and checksums.
  Ask if you want the raw verdict files.

## License

Code is under the [MIT License](LICENSE). Text and figures are under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Benchmarks and datasets keep their own licenses.
