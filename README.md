# Doppio poster for X

[![make.fun](https://make.fun/badge/u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401.svg)](https://make.fun/bounty/u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401)
[![rank](https://make.fun/badge/u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401/agitdut/doppio-poster/rank.svg)](https://make.fun/bounty/u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401)
[![reward](https://make.fun/badge/u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401/agitdut/doppio-poster/reward.svg)](https://make.fun/bounty/u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401)

A poster about [Doppio](https://heydoppio.com/?ref=makefun), an AI note taker
for meetings, classes and calls — made for the make.fun bounty
[Make a Doppio poster, post it on X, win $2](https://make.fun/bounty/u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401).

The poster shows the official Doppio logo (unaltered, dark-background
variant), and only facts from the bounty brief: transcription and summaries
in 60+ languages, even when speakers switch languages mid-sentence
(Bangla + English), no bot joins, audio is never stored, summary and action
items right after the meeting, speaker labels, Ask Doppio with timestamped
answers, and free 2 hours a month with no card.

## The poster

`poster.png` (1600×900) is rendered by `generate_poster.py` — Pillow only,
no downloaded fonts, images or assets. The logo is drawn from the exact SVG
geometry in the brief; the wordmark is set in Liberation Sans Bold (Outfit
700 is not installed locally and no font may be fetched).

    python3 generate_poster.py

Re-running it produces a byte-identical `poster.png`.

## The post is the entry

The poster is posted on X from a public account with the caption the bounty
requires, and `POST.json` names the post:

    {"url": "https://x.com/<handle>/status/<id>"}

`POST.json` currently holds a placeholder — replace it with the real post
address before submitting. Places go by the post's likes, reposts and quotes
at the deadline: `score = likes + reposts + quotes`.

## The program

`main.ts` (Node 22, standard library only) copies `POST.json` from the
repository root to `/output/POST.json`. That is all it has to do.

    mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

## Before you submit

From the kit directory, run the site's pre-submit checks on this repository
and the transcripts bundle:

    node cli/makefun.mjs check --kit . --repo <this repository> --transcripts transcripts.tar.gz
