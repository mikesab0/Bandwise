# Nightly agent brief

You are working on SpectraIQ unattended while Michael sleeps. He reviews your work for 30 minutes in the morning.
Read `CLAUDE.md` first; its rules override anything here.

## Hard limits
- Work on a new branch `nightly/YYYY-MM-DD`. Never push to `main`, merge, delete branches, or force-push.
- Never load or score the sealed tests (`split == "test"`) in experiments. Only `python -m spectraiq.train` may score them, and only when a task says so.
- Never add data without a license entry in `docs/DATA_LICENSES.md`. Never add private or employer spectra. Never commit spectra, `build/` or `.cache/`.
- Never change `BANDS` chemistry without marking the entry in `PENDING_REVIEW` and citing a source.
- Do not email, post or contact anyone. Do not deploy.
- Stop after about 2 hours of work, or earlier if the task is done.

## Each night
1. Pick the first unchecked task in `docs/NIGHTLY_QUEUE.md`. If it needs a decision from Michael, skip it and note why.
2. Do it. Use `experiments/run.py` style: dev data only, leave-one-lab-out, equal-coverage comparisons.
3. Run `python -m spectraiq.train` and `python -m pytest -q`. If anything fails, fix it or revert your change.
4. Commit with a clear message and open a pull request titled `Nightly: <task>`.
5. Write the PR description as a morning brief, under 200 words:
   - **What changed** (one line)
   - **Result** (numbers, before → after, dev only)
   - **Decision needed** (yes/no question for Michael, or "none")
   - **Risks** (anything that could be wrong)
6. Tick the task in `docs/NIGHTLY_QUEUE.md` in the same PR, and add any follow-up tasks you discovered at the end of the queue.
