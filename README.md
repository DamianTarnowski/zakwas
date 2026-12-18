# Zakwas

*Zakwas* is Polish for sourdough starter: a culture you keep feeding, where each batch seeds the next.
Sometimes it rises and sometimes it sours.

This is a home-lab study of one question:

> If a small code model is fine-tuned on its own verified outputs, does it become a better teacher
> for the next generation, at an equal compute budget?

Polish version of this page, with the full chronological status: [README.pl.md](README.pl.md).
Longer write-up in English: [REPORT.md](REPORT.md).

## Short answer

A little, and only on tasks like the ones it trained on. Self-training made the model more reliable
at what it could already sometimes do. It taught it almost nothing new.

- **One round of self-training with a program as the judge works on familiar tasks.** The base model
  solves 63.1% of our template test. A student trained on its own attempts that passed hidden tests
  solves 79.0% (+15.9 points, three seeds). A student trained on unchecked attempts ends below the base
  model, at 59.5%. (E03)
- **The self-trained model is only a slightly better teacher.** Over ten independent lines its student
  beats the student of the base model by 2.6 points (95% interval 1.3 to 3.9). The gain sits on task
  types seen in training (+5.1). On held-out task types it is −2.3 (−4.7 to +0.1). (RP10)
- **No sign that generations compound.** Two rounds against one round with the same total budget: +0.7
  points (−0.4 to +1.9). That excludes an effect of 3 points. A smaller one is possible. (RP10)
- **Little of it leaves the lab.** On public exams the students gain a few points over the base model
  on HumanEval in C# and lose a little on MBPP in C#, and the better teacher shows no advantage. With
  diverse training tasks, scored on a diverse test, the teacher advantage is +0.5 points (−0.6 to +1.5).
  (RP01, RP06, RP07, E07)
- **More data helps a little.** 3.3 times more verified examples and training steps: +0.8 points on the
  public exams. (E08)
- **Showing the model its own failed code hurts.** On tasks the base model failed four times, fresh
  retries solve 34.1%. Retries that see the failed code and the judge's message solve 25.8%. (E10)
- **A result that replicated turned out to be training luck.** A +6.1 point teacher advantage that held
  on three new seeds (E05) fell to +1.2 when the same students were retrained on the same data with
  different training seeds (E06).

![Forest plot of the main contrasts. Only two means reach three points: the self-trained teacher on known task types, and the descriptive comparison with a 14B teacher.](docs/effects.svg)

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
  budget and the decision rule. The card is committed before the first run and is not edited afterwards.
  The git history shows the order.
- **Equal budget, frozen test sets, control groups, at least three seeds.** Later experiments use ten
  independent lines with three trainings per variant.
- **A negative result is a result.** Every run gets a line in the [journal](dziennik.md), failed ones too.
- **Conclusions carry their strength.** [WNIOSKI.md](WNIOSKI.md) marks each one as measured, hypothesis
  or working rule, and says which analyses were made after seeing the results.
- **One lead, many reviewers.** One AI agent leads the project. Other models review cards and results in
  [recenzje/](recenzje/) or carry out commissioned work in [zlecenia/](zlecenia/). The lead answers every
  review point by point in the same file, after checking each remark in the code or the data.

### Who did what

Damian Tarnowski owns the project, wrote the question, set the rules and approved direction and spending.
Experiments were designed, run and written up by AI coding agents: Claude Code (Anthropic) as the lead,
Codex (OpenAI) as contractor and reviewer, Gemini (Google) as reviewer. The constitution calls this
"research automation" and reserves "self-improvement" for the case where the improved model itself
improves the next one. Commits carry a `Co-Authored-By` line naming the model. Nothing here has been
peer reviewed.

## Reading the repository

The lab notebook is in Polish and stays that way, because the cards are frozen records. This page and
[REPORT.md](REPORT.md) are the English layer.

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
