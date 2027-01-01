# Content notes for Food Facts Daily (Instagram, YouTube, Facebook, Threads, Pinterest)
Rewritten weekly by the growth review. The posting task reads this before every post.
Last review: 2027-01-01 (Instagram numbers are lifetime views as of that day).

## GOAL (user, 15-16 Dec 2026): MAXIMUM VIEWS AND FOLLOWERS. Nothing else is fixed.
"Any random theme, just whatever gets the most views." The 63K followers came for funny TV-clip comedy, not food, so keep it broad and fun. Formats are not sacred: the weekly review re-weights the rotation toward the winners.
Hard limits whatever the data says: original content only (no reposted TV/stream/other creators' clips), no real people/celebrities, no copyrighted characters or brands, no gore/shock, nothing false or misleading (check every fact with a web search).

## ROTATION FROM 2 Jan 2027, 08:21 slot (replaces all earlier rotations)
| Slot (UK) | Format | Instagram mode |
|---|---|---|
| 08:21 | HIDE GAME (also the day's only YouTube upload) | trial Reel |
| 12:21 | SOUNDS FAKE BUT TRUE reel (animal/science/body, "you" hook) | NORMAL Reel |
| 17:21 | HIDE GAME, different hidden thing AND different hunter from the morning | NORMAL Reel (A/B test vs the 08:21 trial one) |
| 20:21 | EXPERIMENT (list below) | NORMAL Reel |
queue.md still comes first if it has an entry for the slot. Write "trial: yes/no" in posted.md as now.
Why: trial hide games sit on a ceiling of ~1,200-1,300 views every time; before trial mode hide got 1,500-2,028. 17:21 as a normal Reel tests whether followers push hide past the ceiling. 12:21 moves from find-it (avg 750 as normal Reels) to "sounds fake but true", whose one normal-Reel try (polar bears) got 2,080, the best video of the week; as trial Reels the same format got 134-446. 3 normal tries at 12:21 decide it: keep if avg >= 1,000, else 12:21 goes back to find-it.
Threads, 12:21: find-it still images get 250-500 views there vs 1-20 for everything else. On the 12:21 run, also make a find-it scene (make_challenge.py, type "find") and post its still on Threads with "There's exactly one X hiding in this picture... how long did it take you?" instead of the fact-reel still.

## What's working: Instagram, posts 26-31 Dec (24 posts, total ~24,400 views, up from ~17,600 the week before)
| Format | Posts | Avg views | Range | Avg watch | Skip | Notes |
|---|---|---|---|---|---|---|
| Hide game (trial) | 12 | 1,155 | 312-1,308 | 14-20s | 36-44% | 11 of 12 at 1,146-1,308. Best hot chocolate/owl 1,308, sledge/polar bear 1,285, cake/mouse 1,277. Flop: NYE doughnuts/panda 312 (and teddy/croc 124 on Christmas Day). Most likes: scarf/llama 24, balloon/hedgehog 20 |
| Sounds fake but true (normal) | 1 | 2,080 | | 6s | 47% | Polar bears aren't white. Trial tries: reindeer eyes 446, snow 134 |
| Pick a present / luck / wish (exp, normal) | 5 | 787 | 457-1,574 | 6-14s | 55-74% | Puppy 1,574 then 694, 540, 670, 457. DROPPED (below average, falling, skip 70%+) |
| Find-it (normal) | 6 | 750 | 476-1,478 | 4-6s | 58-72% | Christmas tree 1,478, reindeer 797, rest 476-594. Moved off IG main slot; keep for Threads |
Older: 17-25 Dec hide (trial) avg 1,191; food-myth/fact/quiz/would-you-rather trial reels 117-159 (all dropped). Pre-trial 13-16 Dec: hide 1,653-2,028, find-it 1,566-1,873, food myths avg 1,929 (pasta oil 5,964).

Other platforms (26 Dec-1 Jan):
- Facebook: ~7,500 plays from 24 reels, every one 200-570 (hot chocolate hide 566, tree find 558, pancakes hide 525). No 5K spikes like 19-21 Dec. Page follows 21 -> 22.
- YouTube: hide games are all-or-nothing: popcorn 1,266, pancakes 1,205, leftovers 851, but hot chocolate 0, poppers 1, cake 1, doughnuts 0 (all public). Subscribers 6 -> 6.
- Threads: find-it images 248-500 views (tree 500, reindeer 375, snowman 248); everything else 1-20. Followers 1,643 (flat).
- Pinterest: 558 impressions (was 12), 2 saves, 0 clicks, 0 followers.
- TikTok: Windsor returned all zeros this week (last week 9,168 followers); nothing posted there.

## Baseline for next week's comparison (1 Jan 2027)
Followers: Instagram 62,733 (-64 since 25 Dec; 43 new follows 25-31 Dec, was 29) | Facebook 22 page fans | YouTube 6 | Threads 1,643 | TikTok 9,168 (last known) | Pinterest 0.

## Experiments for the 20:21 slot (one format per night; 3 tries each, then keep or drop; post as NORMAL Reels)
1. 2-4 Jan: WHICH ONE SURVIVES race, tries 1-3: 4-6 emoji racers (animals/foods), "pick one before it starts", obstacles knock them out one by one every 3-4s, winner at the end, ~35-40s, end card "Did yours win? Comment 👇". Needs a small script (copy the hide-game structure in make_hide.py: numbered picks, eliminations, payoff at the end). If the script isn't ready, run a "sounds fake but true" reel instead and say so in posted.md.
2. 5-7 Jan: SPOT THE DIFFERENCE, tries 1-3: two emoji scenes stacked top/bottom with 3 differences, "Only 1% can spot all 3", timer, circles reveal at the end, ~20s. Build from make_find.py's scene() with the same seed, then change 3 items.
Keep going: sounds fake but true is now in the 12:21 slot (judge it there).
Write "experiment: <format> try n/3" in posted.md so the review can judge it.

## Rules for every video
- First 1-2 words are a shock or a "you" ("Stop", "You've", "Nobody"); the question or title is on screen and something moves in frame 1.
- An event every 2-3 seconds; say why to stay ("only 2 survive", "answer at the end"); payoff at the very end; end card asks for a comment. Aim for a skip rate under 50%.
- Games 35-46s beat short reels on watch time (hide 14-20s watched, short reels 5-6s).
- Captions: short hook + comment prompt + 4-6 hashtags (#foodie only on food videos). Check hashtag spelling (past typos: #minecpies, #braintease).
- Until 6 Jan, New Year/winter themes are fine; from 7 Jan use everyday stuff (phone, keys, remote, socks, homework, pizza) and food.
- Shop line only on food-themed videos, at most once a day, never inside the video. CIAO20 has ended: no code.
- YouTube takes 1 upload a day (Windsor plan limit): 08:21 run only.

## How to make each format
- HIDE GAME: copy a specs/hide_*.json, change thing, hunter (animals only), title, order (8 of the 10 numbers get taken, 2 survive), seed and voice words. `python3 make_challenge.py specs/<x>.json v/<x>.mp4` (type "hide"). Fresh ideas (not yet used): keys 🔑 from a magpie, homework 📚 from a dog, chips 🍟 from a seagull, trainers 👟 from a puppy, lunchbox 🍱 from a raccoon, phone charger 🔌 from a hamster, ice cream 🍦 from a penguin, toothbrush 🪥 from a cat, wallet 👛 from a crow, burger 🍔 from a bear. Check posted.md for the thing + hunter pair first.
- SOUNDS FAKE BUT TRUE: make_reel.py with 3 voiceover segments (35-45 words), Pexels clips (new-style file URLs, download directly), voice "kokoro:af_heart" (the user's choice), hook_text 3-5 words starting "You've never..." / "X aren't actually...". 13-18s, question with two answers at the end ("black or white?"). Fact must be solid (2 reputable sources). Used: snow isn't white, reindeer eyes, polar bears.
- FIND-IT GAME (Threads still at 12:21; fallback for the IG slot): copy a specs/find_*.json (type "find"): one target emoji hidden among similar decoys, target position spread around the grid, reveal at the end. `python3 make_challenge.py specs/<x>.json v/<x>.mp4`. Avoid decoys that render as the target (☃️ vs ⛄).
- Retired but still working: pick a present / luck / wish (make_hide.py with 'reveals'/'end_*'/'speed'), outline / match / orbit (pause), tier via make_challenge.py; toast/tea poll via make_rate.py; quiz and would-you-rather via make_reel.py.
- Check 4 stills before posting: nothing cut off, footage matches the words, question visible at the end.
- Threads and Pinterest take a still image from the video. On Threads, ask a question people can answer without the video.

## Avoid
- Repeating anything in posted.md, or the same hidden thing + hunter combination.
- Pick a present / luck / wish, quiz, would you rather, food-myth reels, pause challenges, tier lists, toast poll in the main slots (all well below hide).
- Posting fact reels as trial Reels (they die at 110-450).
- Neutral "did you know" openers, slow intros, contested "facts" (e.g. the Pizza Margherita 1889 queen story).
