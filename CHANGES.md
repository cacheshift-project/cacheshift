# What changed for the final presentation (Sprint 4)

This page lists everything we improved between the Sprint 3 demo and the 4 Dec 2026 poster session: what each change is, why we made it, what it showed, and how to run it. Everything here is tested (163 tests pass) and merges cleanly with `main` as of 29 Nov 2026.

**In one paragraph:** the report now leads with the number that matters most, wrong answers the cache *caused*. A live dashboard shows the gateway working, one question at a time. We re-ran the Sprint 3 questions at about 14× the scale. That showed re-tuning works, and it uncovered a real problem: a cache setting that was safe on ARC caused 567 wrong answers on MMLU. We built a fix (the **difference check**, 88% fewer wrong answers on MMLU) and a **safe setting finder** that picks a setting from your own traffic. We also made the demo reliable offline and redid the poster on the BU ECE template.

## Where the code is

The work is in five pull requests. `main` needs one approving review, so they merge in this order (GitHub retargets each one to `main` as the one below it merges):

| Order | PR | What it adds |
|---|---|---|
| 1 | #58 | The report leads with wrong answers caused by the cache |
| 2 | #59 | Sprint 4 experiments: re-tuning at scale, uneven repeats, reworded questions; router speed fix |
| 3 | #57 | Live demo dashboard |
| 4 | #60 | The difference check, the safe setting finder, robustness checks, the HellaSwag test, demo reliability, poster, docs (includes #57) |
| — | #56 | Spencer's Sprint 3 demo (#50); needs Anthony's approval |

## The changes

### 1. The report leads with wrong answers the cache caused (#58)
- **What:** the first card of the one-page report counts answers that came from *another question's* saved answer and were wrong for this one. Answers that were already wrong and simply repeated are listed but not counted, because the cache didn't cause them. Each number has a 95% range. When a range is too wide to call, the label says "too few questions to be sure" instead of a verdict.
- **Why:** before, the report mixed caused and repeated mistakes. That made the cache look worse on some runs and better on others than it really was.
- **Run:** `python -m cacheshift.report --log <run.jsonl> --out report.html` (add `--settings settings.json` for the safe-setting card).

### 2. Live demo dashboard (#57, extended in #60)
- **What:** a web page that sends questions through the real gateway (cache → router → recorded GPT-4 and Mixtral answers). For each question it shows whether the cache answered it, which model the router picked, and when the cache gave it another question's answer. Running cost, accuracy and GPT-4 share are shown against the plan.
- **Added in #60:**
  - A **Difference check** button.
  - A **Runs compared** table, so two settings can be shown side by side.
  - **Kiosk mode** (`?play=normal&loop=1`) for the poster table.
  - The callout says which question number it is about.
- **Run:** `python -m cacheshift.dashboard`, then open http://127.0.0.1:8050. For the MMLU set, add `--dataset data/mmlu_all_20261127/questions.jsonl`. No API key or internet is needed after the first `--download`.

### 3. Re-tuning at scale (#59)
- **What:** the Sprint 3 pipeline re-run on every RouterBench MMLU question with an official answer key: 13,724 questions. 6,849 set the router's cutoff, and 6,875 are the test stream, sent as 13,750 requests with repeats. Re-tuning is fitted on half of the question groups and checked on the other half.
- **Result:** re-tuning brings the GPT-4 share to **50.2% [48.6, 52.0]** on questions it wasn't fitted to, within ±3 points of the 50% plan. It costs 0.15 points of accuracy. The Sprint 3 ARC demo (970 requests) was too small to tell: 55.3% [48.8, 61.9].
- **Robustness (#60):** a second random question order gives the same result. Across 20 random fit/held-out splits, 16 are within ±3, 3 touch the edge and 1 is at 53.2%.
- **Plan committed before the run:** `docs/sprints/Sprint_4/Retune_Scale_Protocol.md`.

### 4. Uneven repeats (#59)
- **What:** does the cache push the router off budget when easy (or hard) topics repeat more often?
- **Result:** no. Easy topics asked 3× as often: +0.3 points [−0.5, +1.1]. Hard topics: +1.5 [+0.8, +2.2]. Even repeats: +1.3 [+0.6, +1.9]. All are within ±3. Caveat: the router scores topic levels almost the same, so this is a weak test.

### 5. Reworded questions (#59)
- **What:** 120 reworded MMLU questions, to test whether the cache catches the same question asked differently.
- **Result:** at setting 0.90 the cache catches 111 of 120 (97 with the difference check). An exact-match cache catches none. **The rewordings still need our hand check** (shared sheet; they count at ≥ 95% "same meaning").

### 6. The difference check: the fix for the template problem (#60)
- **Problem found:** at setting 0.90 the cache caused **0** wrong answers on ARC but **567 on MMLU (4.1%)**. Most were questions that share a long lead-in or passage, such as the "moral scenarios" questions ("For which of these two scenarios…"). The cache matched the shared text, not the question.
- **Fix:** before reusing an answer, trim the words the two questions share and compare only the parts that differ (similarity ≥ 0.80).
- **Result on MMLU:** 567 → **67** wrong answers (0.49% [0.33, 0.66]; −88%). Accuracy cost: 0.3 points. The cache still answers about half of all questions. Cost per 1,000 questions goes from $0.33 to $0.35.
- **Config:** `difference_check: 0.80` in the gateway config, or `ReplayGateway(semantic_verify=0.80)`.
- **Plan committed before the run:** `docs/sprints/Sprint_4/Difference_Check_Protocol.md`.

### 7. Safe setting finder (#60)
- **What:** one command replays your own traffic at settings 0.95, 0.90, 0.85 and 0.80, each with and without the difference check. It recommends the setting that saves the most while staying under 1 wrong answer in 200 (the top of its 95% range).
- **Result:**
  - **MMLU:** 0.95 + difference check (27 wrong, 0.20%).
  - **ARC and HellaSwag:** 0.95.
  - All three still answer about half the requests from the cache.
- **Run:** `python -m cacheshift.setting_finder --log <your_run.jsonl> --dataset <questions.jsonl> --out settings.json`.

### 8. Testing the fix on new questions: HellaSwag (#60)
- **What:** we tested whether the difference check works on a dataset we never tuned it on. The plan, including the pass mark of under 1% wrong, was committed before the run.
- **Result:** the fix helps less there. Wrong answers fall from 329 to 215 (2.13% [1.70, 2.55], −35%), which misses the bar. HellaSwag asks for different endings to the same video clip, and those really are alike. We report this as it came out and did not re-tune on the test set. The safe setting finder covers the gap by recommending 0.95 there (23 wrong answers).
- **Plan:** `docs/sprints/Sprint_4/HellaSwag_Generalization_Protocol.md`.

### 9. Demo reliability (#59, #60)
- **Router speed fix:** the router used 4 threads even on 2-core laptops, which made it about 40× slower (15.3 s per question instead of 0.35 s). It now uses at most as many threads as the machine has cores.
- **Saved router scores:** scores are cached on disk. Scores for every ARC, MMLU and HellaSwag question ship in `data/router_scores_20261127.jsonl.gz`, so the dashboard starts without re-scoring.
- **Preflight check:** `python -m cacheshift.preflight` checks Python, packages, downloaded models, the question set, saved scores and the port in a few seconds. It prints OK or FIX, with how to fix each item.

### 10. Poster (#60)
- **What:** `docs/poster/CacheShift_Poster_40x30.pdf`, the print file, 40 × 30 inches landscape.
- **Follows the BU ECE template:** header band with BU and ECE logos, red section bars, three columns, References and Acknowledgments boxes.
- **Follows Prof. Horenstein's poster guide:** under 250 words of text, bullets, charts carry the results, and a QR code (checked to scan) to this repository.
- **Printing steps:** in [`docs/poster/README.md`](docs/poster/README.md).

## Before and after

| | Sprint 3 | Final |
|---|---|---|
| Questions tested | 970 ARC | 13,724 MMLU + 10,029 HellaSwag + ARC, plus 777k real chat prompts (Sprint 2) |
| Re-tuning verdict | Too few questions to tell | Works: 50.2% [48.6, 52.0] vs 50% plan |
| Wrong answers caused (MMLU, 0.90) | Not measured | 567, then 67 with the difference check |
| Choosing a cache setting | By hand | Safe setting finder, from your own traffic |
| Report | Mixed caused and repeated mistakes | Leads with mistakes the cache caused, with ranges |
| Demo | Script and static report | Live dashboard, kiosk mode, works offline, preflight check |
| Cost per 1,000 MMLU questions | — | $1.45 all GPT-4, $0.70 router, $0.33 router + cache |

## Limits
- Benchmark questions and recorded answers only; no live model calls or real users.
- The difference check is tuned for questions sharing long intros (MMLU). It helps much less where different questions really are alike (HellaSwag), so use the setting finder rather than one fixed setting.
- The 120 rewordings were machine-written and still need our hand check.
- The planned user interviews didn't happen, so who the user is remains an assumption.

## How we checked it
- Every experiment's plan was committed before it ran. Outcomes are reported whatever they showed.
- 163 automated tests pass on the final branch and on `main` with all five PRs merged.
- Full results with ranges: [`docs/sprints/Sprint_4/Sprint4_Experiment_Results.md`](docs/sprints/Sprint_4/Sprint4_Experiment_Results.md).
