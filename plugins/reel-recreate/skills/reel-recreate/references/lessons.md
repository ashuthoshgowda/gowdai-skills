# Lessons: what paid reels cost and taught

Read this before step 4 (the spec) and again before step 5 (the first paid step). Add your own lessons at the bottom, one line per reel: the date, the post id, what went wrong or right, and the rule it changes. Never write customer names or personal data here.

## The first reel: a 42.5 s phone-call reel, recreated with MAGI-2

About three quarters of the credits went on takes that never made the final cut: two early tests, two takes of the call that played too fast, three montage shots and a voice line for a montage that was later cut. The kept cut used one 20 s take of the call, one closing line and one still.

Why the retries happened:

1. **The script changed after paid takes.** The last line and the ending changed. More than half the spend was made before that was settled.
2. **Pace.** Ten spoken lines in 16 s rush. 20 s fixed it.
3. **MAGI-2 copies props and bodies from the reference video.** Paper fell instead of our props, objects came through in the wrong colours, and the reference actor's hand tattoos appeared on our character.
4. **The concept was misread in the first cut.** In the reference, the man on the phone is the product's model. The first cut used product footage instead. That cost time, not credits.
5. **A new voice for every take.** MAGI-2 cannot take a start image and an audio reference together, so a take started from a frame changed the voice.
6. **Slow and failed jobs.** 6 to 25 minutes a job; one timed out after an hour and was refunded.

## Two "make a video like this" jobs, rejected after paid work

Both were rejected after paid video and stills: "it's all bad". The brief never fixed the sound or the look standard before work started, so each round fixed one thing and exposed the next.

* Most of the spend went on shots nobody wanted: the job assumed "same idea, phone realism" without asking "same scenes or same idea?".
* An actor was rejected only after paid video. The face had never been shown as a free still.
* MAGI-2 with a video reference and an image reference copied the still's framing and ignored the clip.
* A prompt for "a faint voice from the phone" made MAGI-2 invent mumbling.
* Face-only references drifted across 9 stills: clothes, glasses and hair changed.
* A reused song had explicit lyrics, caught only at the subtitle step.
* Tools were refused mid-job (a voice tool, an HTML renderer), which held the reel up after a delivery time was promised.
* A silent stills preview sent to a stressed client was read as the finished reel.

## An action reel with a car near miss: 31 clips made, 5 used

25 Seedance and 6 MAGI-2 clips, 5 in the final cut (4 MAGI-2, 1 Seedance). About five sixths of the credits went on rejected takes, in about 7 rounds of changes.

* Batches of 6 and 7 clips were made before the look was agreed, then the whole batch was rejected.
* Every rejection was about motion (car speed, aim, distance, the cut point). The brief said nothing about motion.
* The frame by frame study of the near miss came only after the rejections.
* An end image of a parked car made Seedance ease the car to a stop.
* 2 s reference windows held part of the next shot, which leaked into the generation.
* Seedance 2.5 Flash 480p never got the near miss right in 25 clips. MAGI-2 1080p got all 4 kept shots.
* The limit went up in about 10 small yeses. Each looked small; the total did not.

## The rules for every reel

1. **Lock the brief before any spend:** shot for shot or our own take; format (vertical or landscape, length, phone look or cinematic); the script, every line and who says it; the sound (voice source, music, transcribed and checked); the face; the outfit; the reference frames. Agreed in writing. A change after that is a new quote and a new yes.
2. **Watch the whole reference first.** Who is on screen in every part, what they do with the product, and how each cut is hidden.
3. **Real product first.** Record or render the real product before writing a single prompt. Often real footage and a render make the whole reel for 0 credits.
4. **Free proof before paid video.** One complete preview with sound and no paid video (stills or a storyboard on the timeline, the real or placeholder audio). Then the actor still for a yes, then one matched still per shot, side by side with the reference frame. Only then video.
5. **Give each spoken line about 2 s** on the clock. Ten lines need about 20 s.
6. **Test the riskiest shot first, one take.** Usually the dialogue, or the product closest to the lens.
7. **Block what the reference carries in.** In every prompt with a video reference: "Ignore the objects held in the video reference. No tattoos. No text, logos or phone screens."
8. **Never prompt an unscripted voice.** Write every line; off-screen voices go on in the edit.
9. **Quote again with the final text,** and price from each shot's real minimum length. Check the balance live.
10. **Keep one subject.** The same approved still, plus the wardrobe reference, in every take.
11. **A new line for someone already on screen:** their own earlier lines as `audio_references` (at least 2 s) with the shot as a video reference, or the whole speech in one take.
12. **Check every tool once before promising a time.** A free read is enough. Say a blocked tool in the brief, not after the yes.
13. **Label every draft in its first line** ("timing draft, no sound, not the reel"), or do not send it.
14. **Do not wait in a loop on slow jobs.** Give the job id and check when asked; check the balance for refunds.
15. **One test shot, a yes, then the rest.** Never a batch before the look is agreed on one shot.
16. **Lock the motion in physical words** for an action reel: how fast, from where, aimed at what, cut at which frame. It is in the brief and gets a yes before any still.
17. **Study the key mechanic frame by frame before the brief,** not after the first spend.
18. **For speed, give only a start image.** An end image slows the action to a stop.
19. **One reference clip holds one shot only.** Trim it so no frame of the next shot leaks in.
20. **A talking character in an action shot goes to MAGI-2 first.** Test the hardest shot on 2 models before any batch.
21. **One limit per reel, agreed up front.** Every spend message shows the running total against it. Stop and report at 80%.

## Where each job runs

| Job | Where | Cost |
|---|---|---|
| Breakdown, transcript, cut list | Claude: `breakdown.py`, ffmpeg, whisper, a transcript that came with the video | 0 |
| Script, spec, review pages | Claude | 0 |
| The real product: footage, a screen recording, a real result | Your own product and people | 0 |
| End card, captions, text cards, card renders | Claude: your HTML or Remotion templates (**reel-text**, **instagram-formats**) | 0 |
| A timing preview with sound | Claude: ffmpeg on stills or the reference's own shots (`assemble.py --placeholder reference`) | 0 |
| An actor still, a matched still per shot, the product in a scene from a real photo | Higgsfield GPT Image 2.6 | about 0.75 a still (quote first) |
| A photoreal scene without speech | Higgsfield Seedance 2.5 or Wan 2.6, a real photo plus one reference clip | 2 to 16 a second (quote first) |
| A person speaking on camera | Higgsfield MAGI-2, sound on, a matched still or your still plus one reference clip; only with a recorded yes | 2.5 a second (quote first) |
| A voice only, off camera | A founder's own voice first; ElevenLabs only after a yes to the price | Paid (quote first) |
| A placeholder voice to test timing | Free text to speech in an editing app | 0 |
| Cut, whips, flashes, grade, phone sound, voice match | Claude: ffmpeg | 0 |

## Free tricks that worked

* **Whip pan:** the outgoing and incoming frames, each with a strong horizontal blur (`gblur=sigma=70:sigmaV=1`), slid left over 10 frames, with a short pink-noise whoosh.
* **White flash:** 2 frames of white (or your light background) between shots.
* **A line with no matching voice:** put it on a text card, then cut back to the face for the rest. Preferred to a paid remake.
* **Voice match:** third-octave EQ from the average spectra of the two voices (`firequalizer`), plus a little of the scene's room tone.
* **Captions without `drawtext`** (some ffmpeg builds have none): use **reel-text** first. For a PNG overlay, give each still its own input with `-loop 1 -framerate N -t L` before a fade or `enable='between(t,a,b)'`. A one-frame input ends before its fade-in and never shows; a concat list of PNGs drops every frame after t=0.
* **Voices before video.** Mix the voices to a wav first, then map it as a plain input and mux. A voice `amix` (with `adelay`, `apad`, `atrim`) in the same graph as a long video chain can deadlock with no error in some ffmpeg builds. Pad the voice bus (`apad`) before `sidechaincompress`.
* **Measure every cut and export.** `ebur128` with `framelog=quiet` and `-vn` (the per-frame log floods the output), and `ffprobe`, including the audio stream length. Limit with `alimiter=limit=0.85:level=false`, then `loudnorm=I=-14:TP=-1.5` (the **video-qa** ceiling is -1 dBTP; -1.5 leaves room).
* **Text cards without a browser:** build the card on a black page, export PNG, then overlay with `blend=all_mode=screen` in `gbrp` on a copy with a black box drawn where the card goes.
* **Local fonts in headless Chrome** load only with `--allow-file-access-from-files`; without it captions silently fall back to Helvetica.
* **Clean seconds only:** contact sheets at 4 to 5 frames a second find the seconds of a flawed take with no tattoos, wrong objects or drift.

## Your lessons

Add one line per reel below: date, post id, what happened, the rule it changes.
