---
name: travel-cinematic-edit
description: Coordinate the WanderFilm Studio travel-media workflow from source inventory through photo/video review, story planning, timeline generation, rendering, and verification.
---

# Travel Cinematic Edit — WanderFilm Studio

## Purpose
Create a story-led cinematic travel film from user-owned photos, videos, and authorized music. This skill coordinates specialized analysis skills; it does not replace executable project code.

## Workflow
1. Establish the project contract: source directory, separate output directory, target duration, aspect ratio, resolution, frame rate, supplied/authorized music, and accepted prior versions.
2. Inventory: run wanderfilm scan and wanderfilm analyze. Preserve source paths and metadata. Never modify originals.
3. Photos: use photo-dedup to group exact and near duplicates. Review each cluster; do not choose solely by file size. Consider sharpness, exposure, resolution, composition, expression, and story value. Keep distinct moments even when visually similar.
4. Videos: use footage-analyzer to inspect metadata, sample the full duration, extract contact sheets, segment scenes, and produce a shot list with source in/out timecodes. A clip is not rejected merely because its first frame is poor.
5. Technical QC: use qc-video to report black/frozen frames, blur, audio defects, and other measurable issues. QC is diagnostic, not an aesthetic score; report timestamps and severity. Do not silently repair sources.
6. Human review: mark candidates selected, rejected, or needs review. For video, retain source clip path plus usable segment time ranges. Do not collapse an entire video to one thumbnail decision.
7. Story plan: build a simple arc such as hook → arrival → journey → landscape/highlights → human detail → aftertaste. Balance wide, medium, detail, movement, people, and atmosphere. Do not force every cut to a beat.
8. Audio plan: separate dialogue, location sound, and external BGM. Use only user-provided or authorized music. Preserve meaningful ambient sound.
9. Timeline and render: generate an editable timeline, review shot order and in/out points, render to a new output path, and verify the encoded file.

## Output contract
- Inventory and metadata report.
- Photo duplicate clusters and representative candidates.
- Video shot list with source time ranges and contact sheets.
- QC report with timestamped findings.
- Human review decisions.
- Storyboard and editable timeline/EDL.
- Final render and verification report.

## Safety and honesty
- Source media is read-only. Generated files go to a separate, versioned output directory.
- Never overwrite an accepted render or existing report by default.
- Skill instructions do not imply that referenced scripts or models are installed. Verify paths and dependencies before execution.
- Do not claim semantic AI understanding unless a configured provider actually analyzed the media.
- A missing or failed video frame extraction is not proof that the source video is unusable; report the failure and keep it for review.
- Do not use a technical QC score as the sole reason to discard a visually valuable shot.
- Do not automatically download copyrighted music.
