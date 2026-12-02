# Setting up independent reviewers

Each record needs two independent assessments under the same criteria. How the reviewers are run can vary; their independence cannot.

## Inputs

Give each reviewer only:

- the filled-in brief;
- the **blind criteria copy**: the approved criteria with record-specific rulings, researcher examples by ID and the screening procedure removed;
- the records file, and nothing else.

Neither may see the other's output, earlier screens, reconciliation files, the methods log, status files or the criteria conversation.

## Starting them

- Use whatever independent agents the platform offers. Prefer two different model families; otherwise two fresh sessions of one model, disclosed.
- Start on the cheapest model likely to pass the checks; move up a tier for a rerun if it fails them. Record the model, ID and effort actually used.
- Batch size is flexible. One reviewer's share may be split across several fresh sessions on the identical brief when its context would otherwise overflow; record the split.

## Checking blinding

A fresh session is not proof of blinding. Some platforms automatically load project instructions, memory or workspace files into every agent. Check what each reviewer received (its transcript, or ask it to report any context it was given beyond the brief). A reviewer's own statement that it ignored that context does not settle it. If a reviewer received memory, project instructions or earlier conversation that could hold the researcher's views or rulings, tell the researcher and offer a rerun in a clean session (memory off, or the manual route); if they decline, record the exposure as a limitation. If it saw a prior ruling or the other reviewer's work, rerun the affected work in a clean session.

## The manual route (no reviewer agents available)

If the lead cannot start independent agents, say so and offer this:

1. The lead writes both briefs, the blind criteria copy and the records as files the researcher can download.
2. The researcher opens two fresh chats (ideally with different models and memory switched off, for example a ChatGPT Temporary Chat or a Claude incognito chat), pastes or attaches one brief and its files into each, and uploads the two outputs back together with each reviewer's report and the model each chat used.
3. If a report or model name is missing, ask for it before reconciling: the report is where context exposure shows. Then validate and reconcile as usual, and apply the blinding check above to each report. The methods log records the manual route and the models the researcher used.

Use the chat options in the brief template: the two files attached, a running table in place of a scratch file, and the CSV returned as a downloadable file or a code block. Keep every rule about reading in full, blinding, codes and output columns unchanged.

The lead must never fill in for a missing reviewer by screening the records itself.

## Accepting or rejecting output

Validate every output before using it, with the scripts or, without code, by hand record by record. Rerun rather than patch a failed output. Keep rejected outputs under a `-rejected` name, and record which check failed and what was rerun. A reviewer's own report that it skipped or skimmed text is a failed check.
