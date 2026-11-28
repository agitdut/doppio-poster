# Doppio poster — agent notes

Bounty: `u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401`
("Make a Doppio poster, post it on X, win $2"). Opens 27 Nov 2026 17:00 UTC,
deadline 29 Nov 2026 17:00 UTC. Reward $2, top 1 by engagement
(likes + reposts + quotes) after the deadline.

## What to post on X (from @jettzzs37, public account)

Attach `poster.png`. Caption — the required text exactly, plus our own words
before it and one play code:

> AI note taker in 60+ languages. No bot joins. Try free: heydoppio.com/?ref=makefun @heydoppio
>
> makefun-hawk-sidecar-cavern

(Backup code: `makefun-scallop-hive-guppy`.)

## Build

`generate_poster.py` renders `poster.png` (1600×900) with Pillow only.
`main.ts` copies `POST.json` to `/output`. `POST.json` is still a
placeholder — replace it with the real post URL after posting, then the
entry can be bundled and submitted.
