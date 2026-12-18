# Content notes for Food Facts Daily (Instagram, YouTube, Facebook, Threads, Pinterest)
Rewritten weekly by the growth review. The posting task reads this before every post.
Last review: 2026-12-18 (Instagram numbers below are lifetime views as of that day).

## GOAL (user, 15-16 Dec 2026): MAXIMUM VIEWS AND FOLLOWERS. Nothing else is fixed.
"Any random theme, just whatever gets the most views." The 63K followers came for funny TV-clip comedy, not food, so keep it broad and fun. Formats are not sacred: the weekly review re-weights the rotation toward the winners.
Hard limits whatever the data says: original content only (no reposted TV/stream/other creators' clips), no real people/celebrities, no copyrighted characters or brands, no gore/shock, nothing false or misleading (check every fact with a web search).

## ROTATION FROM 18 Dec 2026, 20:21 slot (replaces all earlier rotations)
| Slot (UK) | Format |
|---|---|
| 08:21 | HIDE GAME (also the day's only YouTube upload) |
| 12:21 | REAL-FOOTAGE REEL: a food or kitchen "you've been doing it wrong" / myth claim |
| 17:21 | HIDE GAME, different hidden thing AND different hunter from the morning |
| 20:21 | EXPERIMENT (list below) |
queue.md still comes first if it has an entry for the slot.

## What's working: average Instagram views per post
| Format | Posts | Avg views | Avg watch | Notes |
|---|---|---|---|---|
| Food-myth real-footage reels (13-14 Dec) | 9 | 1,929 | 5.6s | Best single posts, but uneven: pasta oil 5,685, pepperoni 3,144, strawberries 2,411. Without pasta oil 1,459; typical (median) post 1,163 |
| Hide game | 4 | 1,507 | 15.1s | Most consistent (1,216-1,859) and most likes. Presents/raccoon 1,859 with 11 comments |
| Find-it | 3 | 1,254 | 6.0s | Cookie 1,378, strawberry 1,391, upside-down face 993 |
| Pause challenges | 4 | 1,132 | 3.4s | Very low watch time |
| Old text-on-colour facts (9-12 Dec) | 12 | 715 | 3.7s | Retired |
| Toast poll | 2 | 712 | 3.0s | 991 then 432 |
| Tier list | 1 | 394 | 4.2s | |
| Any-topic fact reels (17-18 Dec) | 5 | 143 | 6.3s | 130-168 each: sharks, flamingos, octopus, teeth, shrinking |
Why hide gets 2 slots although food reels average higher: one video makes that average, and hide wins on typical post, watch time and likes.

CAUTION on the last row: posts since 17 Dec go out as TRIAL Reels (shown to non-followers first), and two of the five were under 12h old. So 143 is not a fair comparison with the older rows. But the cookies hide game was also a trial and got 1,216 in a day, so under the same conditions hide is far ahead so far (one post). Their skip rate (33-57%) was good, and sharks got 1,252 views on YouTube, so the topics may be fine. Next review: re-check these five after 72h.

Other platforms:
- YouTube: from 14 Dec almost every daily upload gets 1,200-1,400 views, whatever the format (hide pizza 1,408, sharks 1,252, bolognese 1,247, presents 1,194). Before that 32-164.
- Facebook: nearly flat at 200-310 plays per reel; a few stall near 0.
- Threads: usually under 60 views; best tomatoes 1,341. Food-fact questions beat "the game is on our Reels" posts. Ask a question people can answer without seeing the video.
- Pinterest: 0 impressions on all 41 pins.

## Baseline for next week's comparison (18 Dec)
Followers: Instagram 62,855 | Facebook 4 | YouTube 5 | Threads 1,644 | TikTok 9,166 | Pinterest 0.
Instagram new follows 11-17 Dec: 40. Instagram total views 11-17 Dec: about 43,000.

## Experiments for the 20:21 slot (one format per night; 3 tries each, then keep or drop)
1. Quiz with the answer at the end (make_reel.py): "Which animal sleeps the least: A, B or C?", clue, then the reveal in the last seconds.
2. "Would you rather" with two real clips and a vote in the comments (make_reel.py).
3. Any-topic "this sounds fake but it's true" reel: only after tries 1 and 2 have run, and only with a "you" hook.
4. "Spot the difference" or "which one survives" race (needs a small new script; the payoff must come at the end).
Write "experiment: <format> try n/3" in posted.md so the review can judge it.

## Rules for every video
- First 1-2 words are a shock or a "you" ("Stop", "You've", "Nobody"); the question or title is on screen and something moves in frame 1.
- An event every 2-3 seconds; say why to stay ("only 2 survive", "answer at the end"); payoff at the very end; end card asks for a comment. Aim for a skip rate under 50%.
- Reels 15-25s, big captions, easy either/or question. Hide games about 40-45s.
- Captions: short hook + comment prompt + 4-6 hashtags (#foodie only on food videos).
- Until 6 Jan, use Christmas/winter themes often (the presents hide game was the best one).
- Shop line only on food-themed videos, at most once a day, never inside the video.
- YouTube takes 1 upload a day (Windsor plan limit): 08:21 run only.

## How to make each format
- HIDE GAME: copy a specs/hide_*.json, change thing, hunter (animals only), title, order (8 of the 10 numbers get taken, 2 survive), seed and voice words. `python3 make_challenge.py specs/<x>.json v/<x>.mp4` (type "hide"). Fresh ideas: chocolate 🍫 from a baby 👶, money 💰 from a fox 🦊, games console 🎮 from a cat 🐱, Christmas dinner from a bear 🐻, sweets from a squirrel 🐿️, TV remote from a puppy 🐶.
- REAL-FOOTAGE REEL: make_reel.py with 3 voiceover segments (35-45 words), Pexels clips, voice "kokoro:af_heart" (the user's choice), hook_text of 3-5 words.
- Retired but still working: find, outline / match / orbit (pause), tier via make_challenge.py; toast/tea poll via make_rate.py.
- Check 4 stills before posting: nothing cut off, footage matches the words, question visible at the end.
- Threads and Pinterest take a still image from the video.

## Food reel ideas for 12:21 (verify before posting)
Rinsing pasta after cooking; washing raw chicken; searing meat "to lock in juices"; storing bread in the fridge; La Befana's black sugar "coal" (early Jan); 12 grapes at midnight in Spain (30-31 Dec); fortune cookies aren't from China; why apples float.

## Avoid
- Repeating anything in posted.md, or the same hidden thing + hunter combination.
- Pause challenges, tier lists, toast poll, find-it (below the two leaders).
- Neutral "did you know" openers, slow intros, contested "facts" (e.g. the Pizza Margherita 1889 queen story).
