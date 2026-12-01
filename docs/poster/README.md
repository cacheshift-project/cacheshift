# Poster presentation (4 Dec 2026)

![CacheShift poster](CacheShift_Poster_preview.jpg)

- **Print file:** `CacheShift_Poster_40x30.pdf`, 40 × 30 in landscape, standard embedded TrueType fonts, QR code checked to decode, following the BU ECE poster template (header band, red section bars, three columns, references and acknowledgments) and Prof. Horenstein's guide (under 250 words of text, bullets, figures first, QR code to this repo).
- **Printing** (ECE poster printer, ECE office hours 9–5): log into ECE-PHO321-05, open the PDF in **Adobe Reader DC** (not a browser), print to `\\eng-printer\ECE-PHO321-poster`, set the size to 30 × 40 (Properties → Paper Options → Document Size: Custom), and rotate 90° or 270°. Bring the PDF on a flash drive.
- **Editable poster:** the Claude design canvas "CacheShift poster (4 Dec)". `build_poster.py` regenerates the canvas file (`CacheShift_Poster.dc.html`) with all chart geometry computed from the numbers in it.
- **Every number on it** comes from [Sprint 4 results](../sprints/Sprint_4/Sprint4_Experiment_Results.md), [Sprint 3](../sprints/Sprint_3/README.md) or [Sprint 2](../sprints/Sprint_2/README.md).

## At the table
- Live demo: `python -m cacheshift.dashboard --dataset data/mmlu_all_20261127/questions.jsonl` (see the README). Suggested order: 0.90 on Fast until a "moral scenarios" question gets another one's answer; pause; turn on **Difference check**; run to the same point; show **Runs compared**.
- Backup: a 72-second screen recording of exactly that run (shared separately; not committed, 12 MB).
- What didn't hold (say it, it's no longer on the poster): our first headline, "caching breaks routing budgets", because the drift was too small; and the planned user interviews never happened.
