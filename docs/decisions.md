# Refinement decisions

Decisions taken in the refinement session. They refine `design-agent-brief.md`, which stays unchanged.

## Scope and content

- **Unit of post:** one post per bell tower (one entry in the list). Posts are not grouped.
- **Minimum length:** 100 words for the web post (replaces the 300-word criterion in the brief). A typical book entry is about 100 words, so posts will sit close to the minimum.
- **Language:** Catalan for the web post and all messages (Telegram, X, Instagram).
- **Frequency:** weekly, Thursday 19:00 trigger; approval deadline 21:00 the same day.
- **Facts:** only facts from the book. The agent paraphrases and credits the book as the source.
- **Coverage:** the list has 1475 parish towers and the book's cover mentions 1505. Kept as is; the 865 non-parish towers are out of scope.

## Rights

- The author has given permission to use the book's text and photographs.
- Open question: some photo filenames credit a photographer (e.g. `Girona, Sant Feliu, d'Artur Gonzàlez, 1995, 1.tif`). Confirm the permission covers those photos.

## Lists and state

- `inputs/llista-esglesies-campanars.csv` is never modified.
- `inputs/last-posted.csv` is the only state file. It is updated after each successful publish.
- The "Linia del PDF" column is replaced by the printed page number. The line number depends on the `pdftotext` version.

## Images

- Source: `inputs/images/campanars/<n>/`, one folder per index number (1 to 1505).
- Requirement: 2 images in the web post, 1 in the Instagram post. Instagram needs a public URL, so images are uploaded to the WordPress media library first.
- Findings: 42 folders are empty; 2 files are `.tif` and need converting to JPG; folder numbers do not follow the CSV order and the CSV has no ID column. Photos must be matched to entries by municipality and parish name.
- Entries with fewer than 2 photos are flagged as low quality, as the brief requires.

## Execution

- Runs on the owner's computer first.
- The pending approval is saved to disk, so a restart does not lose a waiting approval. The run polls Telegram until 21:00.
- Credentials go in a `.env` file, not in git.

## Open before build

1. Confirm the photographer credits are covered by the permission.
2. Confirm the photo-to-entry matching approach: a generated mapping file for review before the first run.
