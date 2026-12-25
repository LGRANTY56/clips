# Content notes for Food Facts Daily (Instagram, YouTube, Facebook, Threads, Pinterest)
Rewritten weekly by the growth review. The posting task reads this before every post.
Last review: 2026-12-25 (Instagram numbers are lifetime views as of that day).

## GOAL (user, 15-16 Dec 2026): MAXIMUM VIEWS AND FOLLOWERS. Nothing else is fixed.
"Any random theme, just whatever gets the most views." The 63K followers came for funny TV-clip comedy, not food, so keep it broad and fun. Formats are not sacred: the weekly review re-weights the rotation toward the winners.
Hard limits whatever the data says: original content only (no reposted TV/stream/other creators' clips), no real people/celebrities, no copyrighted characters or brands, no gore/shock, nothing false or misleading (check every fact with a web search).

## ROTATION FROM 26 Dec 2026, 08:21 slot (replaces all earlier rotations)
| Slot (UK) | Format | Instagram mode |
|---|---|---|
| 08:21 | HIDE GAME (also the day's only YouTube upload) | trial Reel |
| 12:21 | FIND-IT GAME ("Only 1% can find the ..."), Christmas / New Year / winter emoji | NORMAL Reel (not trial) |
| 17:21 | HIDE GAME, different hidden thing AND different hunter from the morning | trial Reel |
| 20:21 | EXPERIMENT (list below) | NORMAL Reel (not trial) |
queue.md still comes first if it has an entry for the slot.
Why the mode column: under trial mode every non-hide format collapsed to 64-256 views, while before trial mode the same food reels got 1,000-5,900. Posting 12:21 and 20:21 as normal Reels tests whether trial mode is the cause. Write "trial: yes/no" in posted.md as now.

## What's working: Instagram, posts 17-25 Dec (all trial Reels)
| Format | Posts | Avg views | Median | Avg watch | Notes |
|---|---|---|---|---|---|
| Hide game | 14 | 1,191 | 1,240 | 17-20s | Every one 1,160-1,311 except sweets/pig 593. 6-19 likes each. Best: socks/puppy 1,311, money/fox 1,273, snowman/rabbit 1,271. Skip rate 36-45% |
| Food-myth real-footage reels (12:21) | 7 | 159 | 150 | 4-8s | Pasta rinsing 256 best, turkey nap 114 worst. Dropped from the rotation |
| Any-topic fact reels | 5 | 147 | 134 | 5-7s | Sharks, flamingos, octopus, teeth, shrinking. Dropped |
| Quiz, answer at end (exp, 3/3) | 3 | 125 | 124 | 5-6s | DROPPED |
| Would you rather (exp, 3/3) | 3 | 117 | 130 | 5-8s | DROPPED on IG (but presents-or-dinner got 5,633 on Facebook) |
| Sounds fake but true (exp, 1/3) | 1 | 134 | | 5s | Snow isn't white. 2 tries left |
Older, before trial mode (13-16 Dec): food myths avg 1,929 (pasta oil 5,964), hide 1,500-1,960, find-it 1,254 (strawberry 1,743, upside-down face 1,384), pause 1,132, tier 528, toast poll 604.
Instagram total views from 18-24 Dec posts: about 17,600 (previous week about 43,000). Hide games made 16,700 of it.

Other platforms (18-25 Dec):
- Facebook: two levels. 7 reels from 19-21 Dec got 5,290-6,145 plays (hide tree, dinner, money, chocolate, snowman; chicken washing 5,992; would-you-rather presents/dinner 5,633); everything else 160-400. The 5K ones cluster by date, not format. Page follows 7 -> 20.
- YouTube: hide games 1,050-1,341 when they take off (Santa's milk 1,341, snowman 1,211, mince pies 1,207, dinner 1,050) but chocolate 108, cake 78, teeth reel 5. Subscribers 5 -> 6.
- Threads: 0-41 views a post (searing 41, elephant quiz 33). Questions people can answer without the video do best; "hide" game posts get 1-7.
- Pinterest: 12 impressions all week, 0 saves, 0 clicks, 0 followers.
- TikTok: nothing posted; 9,168 followers, ~250 views a day on old videos.

## Baseline for next week's comparison (25 Dec)
Followers: Instagram 62,797 (-58 since 18 Dec) | Facebook 20 page follows | YouTube 6 | Threads 1,643 | TikTok 9,168 | Pinterest 0.
Instagram new follows 18-24 Dec: 29 (11-17 Dec: 40).

## Experiments for the 20:21 slot (one format per night; 3 tries each, then keep or drop; post as NORMAL Reels)
1. 26-27 Dec: "sounds fake but true" tries 2/3 and 3/3 (make_reel.py, "you" hook, 13-18s).
2. 28-30 Dec: PICK A PRESENT, try 1-3/3: 10 numbered wrapped boxes, "pick a number", boxes open one at a time (coal, socks, a sprout... one jackpot at the end), ~40s. Build it from the hide game (copy a specs/hide_*.json, type "hide"), with the gift as the "thing" and a funny opener as the "hunter"; the title asks "what did you get?". It keeps the long watch time that makes hide work.
3. 31 Dec: New Year version of pick a present ("pick a number to see your 2027 luck"), counts as try 3 if 28-30 Dec slipped, otherwise extra.
4. Later: "which one survives" race (needs a small new script; payoff at the end).
Write "experiment: <format> try n/3" in posted.md so the review can judge it.

## Rules for every video
- First 1-2 words are a shock or a "you" ("Stop", "You've", "Nobody"); the question or title is on screen and something moves in frame 1.
- An event every 2-3 seconds; say why to stay ("only 2 survive", "answer at the end"); payoff at the very end; end card asks for a comment. Aim for a skip rate under 50%.
- Games 35-46s beat short reels: hide averages 17-20s watched, short reels 5s.
- Captions: short hook + comment prompt + 4-6 hashtags (#foodie only on food videos). Check hashtag spelling (mince pies went out as #minecpies).
- Until 6 Jan, use Christmas/winter/New Year themes; after that, everyday stuff (phone, socks, remote) and food.
- Shop line only on food-themed videos, at most once a day, never inside the video.
- YouTube takes 1 upload a day (Windsor plan limit): 08:21 run only.

## How to make each format
- HIDE GAME: copy a specs/hide_*.json, change thing, hunter (animals only), title, order (8 of the 10 numbers get taken, 2 survive), seed and voice words. `python3 make_challenge.py specs/<x>.json v/<x>.mp4` (type "hide"). Fresh ideas: party poppers 🎉 from a dog 🐕, New Year cake from a mouse, scarf 🧣 from a llama 🦙, hot chocolate ☕ from an owl 🦉, crackers from a kitten, leftovers 🥪 from a seagull, sledge 🛷 from a polar bear 🐻‍❄️, Christmas jumper from a moth.
- FIND-IT GAME: copy a specs/find_*.json (type "find"): one target emoji hidden among similar decoys, "Only 1% can find the ...", target position spread around the grid, reveal at the end. `python3 make_challenge.py specs/<x>.json v/<x>.mp4`. Ideas: 🎄 among 🌲🌳, ⛄ among ☃️, 🎅 among 🧑‍🎄, 🥂 among 🍷, 🔔 among 🛎️, 🦌 among 🐐🐑.
- REAL-FOOTAGE REEL (experiments only now): make_reel.py with 3 voiceover segments (35-45 words), Pexels clips, voice "kokoro:af_heart" (the user's choice), hook_text of 3-5 words.
- Retired but still working: outline / match / orbit (pause), tier via make_challenge.py; toast/tea poll via make_rate.py; quiz and would-you-rather via make_reel.py.
- Check 4 stills before posting: nothing cut off, footage matches the words, question visible at the end.
- Threads and Pinterest take a still image from the video. On Threads, ask a question people can answer without the video.

## Avoid
- Repeating anything in posted.md, or the same hidden thing + hunter combination.
- Short fact/myth reels, quiz, would you rather, pause challenges, tier lists, toast poll in the main slots (all far below hide).
- Neutral "did you know" openers, slow intros, contested "facts" (e.g. the Pizza Margherita 1889 queen story).
