---
name: critique-grammar
description: Get a blind second opinion on one fsot grammar from a fresh agent that sees the forms, constraints and script facts but not our notes. Use when asked whether an OT analysis is any good or what it is missing, or after changing a model.
---

1. Print the facts and read them:

   ```bash
   python3 tools/critic.py paraguayan-guarani unstressed-target
   ```

2. Write a packet to a new folder outside the repo, under the scratchpad. Add `--say TIER=TEXT` if a row's meaning is wrong in `MEANING`:

   ```bash
   python3 tools/critic.py paraguayan-guarani unstressed-target --pack SCRATCHPAD/critic/guarani
   ```

   The packet has no notes, reasons or doubts of ours. Do not add any to the prompt, and do not say what you expect.
3. Start one fresh `general-purpose` agent per packet with the brief below. Never use a fork: it has read our notes.
4. When it reports, look at what it opened. A run that read the repo or our site is not blind, so discard it.
5. Check each finding yourself: the form, the page or the script output it cites. Report the ones that hold, the ones that do not, and what it missed that we already know. Known doubts are in the header of `forms.toml` and in `lit/`.

## Brief

> You are judging an Optimality Theory analysis of one language. Read PACKET. It has the forms, the constraints, the ranking and facts from a script. Is the analysis right, and what is it missing?
>
> Read only that file and the sources it cites, on the web. Open nothing else in this repository, not even files that your instructions name, and do not look for a site or repository about this project. Write scratch scripts next to the packet if you need them. Change nothing else.
>
> Work in this order.
>
> 1. Before judging, say in two sentences what the sound pattern is, from the forms alone.
> 2. Take the constraints one at a time. Does it state something a phonologist would recognise, or does it describe a few forms? What else could explain the forms it is needed for?
> 3. Take the rows one at a time. Can each label be decided without knowing the output? Look for forms where the row's stated meaning and its labels disagree.
> 4. Ask what the grammar does with inputs that are not listed. Work at least two by hand. Say whether any language does that.
> 5. Look in the cited sources for forms or statements that the analysis leaves out or contradicts. Give the page. If you cannot open a source, say so.
> 6. Give the strongest rival analysis you can, and one form that would decide between it and this one.
>
> Every finding needs a form id, a worked input or a page number. Mark each one as serious (the analysis is wrong or unsupported there), minor, or a question for a specialist. Do not list a fault to have something to say: if a part is sound, say it is sound. A finding you could not check is a question.
>
> Finish with one of "holds up", "holds up with gaps" or "does not hold up", the single most useful thing to check next, and a list of every file and page you opened. Give no numeric score. Keep it under 700 words.

## Limits

- It cannot hear the language and it can misread a source. It does not replace a phonologist.
- Read the findings, not the verdict: two critics with nearly the same findings gave different verdicts. "Holds up" means that this reader found nothing. How it did on known problems is in `lit/critic-calibration.md`.
- Do not change a model because the critic said so. Check the finding first.
