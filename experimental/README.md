# Experimental: photographer styles

These tasks ask an agent to grade a RAW in the style of a known photographer. There is no ground truth, so they are judged by people (for example, blind two-alternative comparisons). They are not Terminal-Bench tasks.

- `styles.json`: 14 photographers and one reference work each. The reference images are copyrighted and are not in this repository; find them by title.
- `tasks/<id>/`: the three round-1 pilot tasks (hido, liamwong, kawauchi). `instruction.md` uses `<REPO>` for the repository path. Put the reference at `tasks/<id>/reference.jpg` and the RAW at `raw/<id>.*` (both git-ignored).
- `round1_submission.json`: what Claude Opus 5.5 submitted in round 1 (2026-12-07).

Pilot RAWs, all from discuss.pixls.us PlayRaw:

| Task | Thread | License |
|---|---|---|
| hido | Celtic Tavern (topic 47030) | CC BY-NC-SA |
| liamwong | An alley at Seoul (topic 53031) | CC BY-SA |
| kawauchi | Colourful backlit drinks (topic 27308) | CC BY-SA |

Round-1 lessons are in [docs/LESSONS.md](../docs/LESSONS.md).
