## ROTATION FROM 17 Dec 2026 (user: "any random theme, just whatever gets the most views") — OVERRIDES EVERYTHING BELOW
Instagram views per post so far: real-footage voiceover reels with a bold claim = the top 3 ever (pasta oil 5,496; pepperoni 3,004; strawberries 2,276). Hide game 1,473-1,650. Find-it 685-1,294. Toast poll 45-868, pause 895, tier list 357. So:
- 08:21, 12:21, 20:21 = REAL-FOOTAGE REEL (make_reel.py, see the posting task's REEL steps) on ANY broad topic, not just food: "you've been doing it wrong", "this sounds fake but it's true", "nobody tells you this", myths everyone believes. Topic pool: everyday life hacks, animals, the human body, space, history, money, phones/tech habits, sleep, school, sport, food. Pick topics with a strong either/or comment question. Facts must be TRUE (verify with a web search).
- 17:21 = pick-a-number HIDE GAME (make_challenge.py, type "hide"), varying the hidden thing and hunter.
- Dropped: find-it, toast/right-amount poll, pause challenges, tier lists (all below average).
Hook rules: first 1-2 words must be a shock or a "you" ("Stop", "You've", "Nobody", "This is illegal in..."); footage moving from frame 1; 15-25s total; captions big; end on the question.
The weekly review keeps ranking by views and may swap these.

# Content notes for Food Facts Daily (Instagram, YouTube, Facebook, Threads, Pinterest)
Updated weekly by the growth review. The posting task reads this before every post.
Last review: 2026-12-11 (only 2.5 days of posting data so far, treat as early signals).

## RETENTION DATA 15 Dec 2026 23:25 (Instagram avg watch time / skip rate / interactions) -> ROTATION NOW
- Pick-a-number hide game (pizza, 45s): avg watch 14.9s, skip 50%, 16 interactions, 1,423 views in <1 day. BEST BY FAR (3x the watch time of anything else).
- Find-it: strawberry 7.4s / skip 50%; cookie 4.4s / skip 66%.
- Fact reels (old): best pepperoni 8.5s, pasta-oil 6.8s (5,496 views); most 3-4s, skip 65-75%.
- Tier list: 4.7s (242 views, early).
- Pause challenges: WORST, 2.8-4.3s, skip 57-79%. DROP them from the rotation.
Rotation from 16 Dec: 08:21 hide game | 12:21 find-it | 17:21 hide game (different theme/hunter from the morning) | 20:21 EXPERIMENT (formats with a payoff at the END, e.g. elimination games, "which one survives", quiz with reveal, would-you-rather with vote countdown).
Experiment ready to use (15 Dec): "what's the right amount?" poll, `python3 make_rate.py specs/rate_<x>.json v/<x>.mp4` (kinds: toast, tea; 12s loop, 5 numbered levels, 'Comment your number'). New kinds can be added to make_rate.py (e.g. ketchup on chips, sugar in tea, butter on toast, gravy on roast). Test it 3 times in the 20:21 slot.
Retention rules for every video: something moving and the question on screen in frame 1 (no static/empty opening); tell viewers why to stay ("only 2 survive", "answer at the end"); an event every 2-3 seconds; the payoff/answer only at the very end; end card asks for a comment. Aim for skip rate under 50%.

## GOAL (user, 15 Dec 2026 23:19): MAXIMUM VIEWS AND FOLLOWERS. Nothing else is fixed.
Formats are not sacred: the weekly review ranks every format/theme by average views, shares and follower gain per post and re-weights the daily rotation below toward the winners (best format gets 2 of 4 slots). Slot 20:21 is the EXPERIMENT slot: try one new original format at least 3 times a week (ideas: "would you rather" with a 3-second vote, "guess the emoji phrase", "spot the difference", "only 1% notice the mistake", satisfying loop/ASMR-style animations, "rate my…" countdown, quiz with 3 answers and a reveal, "which door would you pick"). A format that beats the average stays; one that's clearly worse after 3 tries is dropped.
Hard limits whatever the data says: original content only (no reposted TV/stream/other creators' clips), no real people/celebrities, no copyrighted characters or brands, no gore/shock, nothing misleading.

## THEME UPDATE 15 Dec 2026 23:18 (user's instruction): NOT just food
The 63K followers came from funny TV-clip comedy, not food. Make the games broad, fun entertainment for a general audience. Mix of themes per day: at most 1 in 4 food-themed; the rest from:
- animals (find the 🐼 among 🐨🐻🐨, pause the 🐸 into its outline, "hide your hamster 🐹" from a sneaky 🐍/🦊/🐱)
- emoji faces & feelings (find the one 😐 among 😑😶🫥, find 🙃 among 🙂)
- everyday stuff ("hide your phone 📱 / your money 💰 / your games console 🎮 / your chocolate 🍫" from a 👶 baby, 🐶 puppy, 🐒 cheeky monkey; find the 🔑 among 🗝️🔧🔩)
- Christmas/winter until 6 Jan (find the 🎁 among 📦🧧, hide your presents 🎁 from the 🦌 reindeer, rate Christmas things tier list)
- tier lists of fun non-controversial topics: snacks, pets, school dinners, chores, holidays, Christmas presents, sports, sweets (never real people, brands-as-insults, politics)
Captions: drop #foodie on non-food videos; use #challenge #game #fyp #brainteaser + 1 topical tag. Shop line only on food-themed videos.

## FORMAT CHANGE 15 Dec 2026 (user's instruction, overrides the sections below)
The user wants ALL videos to be the interactive challenge / game formats (like the "pick a number", "find the hidden food" and "pause" videos), not fact reels.
Make every video with ONE command: `python3 make_challenge.py specs/<new spec>.json out.mp4` (examples in specs/). Types:
- "hide"  : pick-a-number hide game (make_hide.py). Vary the thing hidden (pizza, cookie, chips, doughnut, burger, cake...), the hunter (🐭 hungry mouse, 🐶 hungry puppy, 🐱, 🦝 raccoon, 🐻 bear, 🐷 pig — animals only, NO copyrighted characters, NO gore/horror), the order (8 of the 10 numbers get eaten) and seed. Always 2 survivors.
- "find"  : "Only 1% can find X" hidden-object picture (make_find.py). One target emoji hidden among 5-8 look-alike decoys + 15-25 other foods. Add "voice": ["Only one percent can find the <X>. Comment where it is!"].
- "outline" / "match" / "orbit" : pause challenges. Change the emojis, timing (T / win_step) and Pexels clip each time; keep the comment banner + voiceover (see specs). Exactly ONE winning frame.
- "tier"  : food tier list with spicy opinions (make_tierlist.py), 10 items, intro "You won't agree with number X".
Daily rotation (4 slots): 08:21 = "hide" game (it is also the day's single YouTube upload); 12:21 = "find"; 17:21 = a pause challenge (rotate outline → match → orbit); 20:21 = alternate "tier" and "find".
Checks before posting: watch 3-4 stills (ffmpeg -ss) — nothing cut off at screen edges, find-target appears exactly once and isn't hidden under the title box, pause challenge's winning frame really matches. Never repeat the exact same foods+hunter combo (log every video in posted.md).
Captions: short hook + a comment prompt ("Comment your number 👇", "Comment where it is 👀", "Comment LIT 🔥", "Screenshot it ✅") + 4-6 hashtags (#challenge #game #foodie #fyp + one specific). Shop link line at most once a day.
Threads and Pinterest take images: use a still from the video (ffmpeg -ss mid-video -frames:v 1).
Before making a new video, check queue.md for a queued post for this slot.

## Current direction (set by the user 2026-12-10)
- ALL kinds of food facts from around the world: surprising origins, food science, myths, weird facts, food history, "you've been eating it wrong".
- At least 1 post in 4 Italian-themed (shop products are Italian). Data so far says Italian posts get ~3x the views, so when unsure, pick the Italian topic.
- Until 6 January: about 1 in 3 posts on Christmas/New Year food traditions from around the world.
- Product lines in captions only on related posts. End captions with a question.
- YouTube only accepts 1 upload/day (Windsor plan limit): put the day's strongest topic (Italian or Christmas) in the FIRST slot of the day so it's the one that reaches YouTube.


## Format change (2026-12-13, after first-week data)
- Week 1 problem: 60-75% of viewers swiped away in the first 3 seconds, average watch ~4s of 17s, and views per Reel fell from ~1,400 to ~300 when posting went from 1-2 to 4 a day (total daily views stayed flat ~2,000).
- Format from 13 Dec: make_reel.py v3 (real Pexels footage + natural Kokoro voice "kokoro:af_heart" chosen by the user + word-synced captions + music, ~12-16s). The user approved this style; the old text-on-colour videos (make_video.py) are retired.
- Posting stays at 4 a day (user's choice). Make every one count: strongest topics first.
- Hook rules: 4-7 words, a claim that contradicts what people believe ("Real Alfredo has no cream", "You've been eating X wrong"). No "did you know".
- Topic mix: about 2 in 3 posts Italian myth-busters / "Italians would never..." (they get 3x the views); about 1 in 3 general food myths with the same "you've been lied to" angle.

## What's working (IG Reels, views / reach as of 11 Dec)
- Italian myth-busters win: tomatoes "Italian food without tomatoes" 1,511 / 1,147; "nobody in Italy calls it Feast of the Seven Fishes" 1,158 / 931 (also best on YouTube: 132 views).
- General food facts trail: cashews 391, KFC Japan 342, carrots 254, onions 242 (all 0 likes, 0 comments).
- Hooks that correct something people believe about Italy ("Italians don't...", "Italy didn't always...") beat neutral science hooks.
- Engagement is very low everywhere (2 likes, 0 comments across 7 Reels). Ask a simple either/or question in the first caption line and on screen ("Team A or Team B? Comment 🍝 or 🍕").
- Watch time ~4s per view: the fact must land in the first 2 seconds.
- Pinterest: 0 impressions so far (pins under 3 days old; analytics lag). Not enough data yet.

## Fact ideas for next week (checked against reliable sources; re-check wording before posting)
1. (Italian) Tiramisu is young: it appears in the Treviso area of Veneto around the 1960s–70s, not centuries ago.
2. (Italian) Carbonara first shows up in print only after WWII, around 1950.
3. (Italian/Christmas) Panettone comes from Milan and is the classic Italian Christmas gift.
4. (Italian/Epiphany) On 6 January La Befana leaves naughty children "coal" — it's actually black sugar candy (carbone dolce).
5. (Italian) Creamy "fettuccine Alfredo" is an American version; in Rome the original is just pasta, butter and Parmigiano.
6. (New Year) In Spain people eat 12 grapes at midnight, one on each chime of the clock.
7. (Christmas) British mince pies originally contained real minced meat.
8. (Christmas) Mexico's Rosca de Reyes (6 Jan) hides a baby figurine; whoever finds it provides tamales on 2 February.
9. Botanically, strawberries aren't berries but bananas are.
10. Most "wasabi" served outside Japan is horseradish, mustard and green colouring.
11. Pistachios stored in bulk can self-heat and catch fire, so they're treated as a shipping hazard.
12. Fortune cookies most likely came from Japan via California and are rare in China.
13. Apples float because about a quarter of their volume is air.
14. Outside Mexico, vanilla flowers are almost all pollinated by hand.

## Avoid
- Repeating topics already posted: tomatoes, Seven Fishes/la Vigilia, cashews, KFC Japan, carrots, onions, lentils, octopus.
- Slow intros or neutral "did you know" openers with no twist.
- Real people / celebrities (incl. naming inventors of dishes).
- Unverified or contested "facts" (e.g. the Pizza Margherita 1889 queen story). Check every one.
