# Project instructions

Project identity: **WanderFilm Studio (旅迹)**. The repository directory is `WanderFilm-Studio`; use this name in user-facing documentation and project metadata. Keep the existing `travel_vlog` Python import package for compatibility unless a dedicated migration plan and regression tests are approved.

- Keep the original media directory strictly read-only. Never move, rename, modify, or delete source media.
- Write generated artifacts only to a separately selected output directory. Never overwrite existing output files by default.
- Keep media scanning, metadata extraction, visual analysis providers, reporting, and edit planning as separate modules.
- Do not claim AI visual understanding unless an actual provider is configured and used.
- Do not download or select copyrighted music automatically.
- Treat Skill markdown as workflow guidance, not proof that referenced scripts, models, or dependencies are installed. Verify every referenced path before execution.
- Keep photo deduplication, video shot analysis, technical QC, story planning, and rendering as separate stages; do not use technical QC as an aesthetic selection score.
- Preserve compatibility with the existing travel_vlog Python import package unless a dedicated migration plan and regression tests are approved.
- Prefer small, testable changes and run `python -m pytest` after implementation changes.
