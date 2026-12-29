# Instagram Reels patterns: findings for Lokr (29 Dec 2026)

Method: review of our 5 existing reels + 2 web searches on 29 Dec 2026. Most web sources are marketing blogs, not Instagram. Anything we could not verify against Instagram itself is marked **UNKNOWN / UNVERIFIED**. No numbers below are ours; we have **no Lokr view/like/send data yet** (UNKNOWN).

## What our 5 existing reels already do
| # | Reel | Format | Length |
|---|---|---|---|
| 01 | Sunday drill | Scene story, society-group joke | see mp4 |
| 02 | Beta launch | Announcement, city setting | see mp4 |
| 03 | Gupt News | News-anchor whodunit quiz (A/B/C/D) | see mp4 |
| 04 | Dil ka Sale | Shop parody, "pick 1/2/3" comment prompt | see mp4 |
| 05 | Dil ka Exam | Exam-paper parody, "pick 1/2/3" comment prompt | see mp4 |

Common recipe: 1080x1920, Hinglish voice, big sticker text, mascot, comment-bait question, end card. 03/04/05 are all "numbered options + comment a number". 04 and 05 are also both "Dil ka ..." parodies, so a third would feel repetitive.

## Pattern types (≥5)
1. **Fast hook in the first 1-3 s.** Sources agree on "hook early"; they disagree on how long you have (0.5 s for ads, 1-2 s, or 3 s). Hootsuite-style advice links it to watch time/completion. Exact threshold: **UNKNOWN**. *Our rule: the hook question is on screen and spoken in under 2 s.*
2. **Ranking signals: watch time, likes per reach, sends per reach.** Reported by Social Media Today (Jan 2025) from Adam Mosseri; sends matter slightly more for reaching non-followers. A 2026 exact ordering claimed by third-party blogs: **UNVERIFIED**. *Implication: make something people send to a friend ("tag the friend who...").*
3. **Comment-bait / participation formats** (vote, rate, pick a number, tag a friend). Common in the blog sources; our 03-05 already use it. Effect size on reach: **UNKNOWN**.
4. **Captions / on-screen text.** Widely recommended; one vendor says Mosseri called out captions and translations for reach (second-hand, **UNVERIFIED**). A "85% watch on mute" figure appears on a vendor blog: **not verified, not used**. *Our rule: every spoken line also appears as big on-screen text.*
5. **Audio: trending audio as packaging, original content as substance.** Advice varies. We cannot use or check trending licensed audio from this pipeline, so we use original voice + synth music. Whether trending audio would lift Lokr reels: **UNKNOWN**.
6. **Length.** Reels can be up to 3 minutes (since Jan 2025, per search summary). Sources say match length to the job, no fixed best number. **UNKNOWN** what is best for us; we stay short (~30 s) with one payoff per beat.
7. **Series / repeatable format** (same frame, new content). Common advice; helps viewers know what to expect. Our reels are one-offs, so this is a gap (06 is built to be repeatable: "Red flag ya Green flag, part 2").

## Gaps in our reels (found while reviewing the repo)
- **Store/download wording in older reels.** 04 and 05 show an install flow and caption "Free Android app: link in bio"; the shared `endCard()` in `lokr.js` says "Download for Android". Lokr is currently a **website only**. Those reels must not be posted as-is without the user confirming what the link offers. 06 uses its own end card ("Open Lokr in your browser").
- No analytics yet, so we cannot say which reel works. Once posted, record views, average watch time, likes, sends, comments per reel.

## Sources (accessed 29 Dec 2026)
- Social Media Today, Instagram algorithm insights: https://www.socialmediatoday.com/news/instagram-shares-algorithm-insights-for-2025/738034/
- Social Media Today, Mosseri on shares as a reach driver: https://www.socialmediatoday.com/news/instagram-chief-says-post-share-rates-are-now-a-key-driver-of-reach/716540/
- SocialPilot, Reel hooks: https://www.socialpilot.co/instagram-marketing/instagram-reel-hooks
- Upwork, Reels best practices: https://www.upwork.com/resources/instagram-reels-best-practices
- Buffer, Reels guide: https://buffer.com/resources/instagram-reels-instructions-and-ideas-for-small-businesses/
- Primary source still to check: Instagram's own "Instagram Ranking Explained" post (not opened in this pass).
