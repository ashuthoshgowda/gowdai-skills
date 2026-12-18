# Calling Higgsfield

Higgsfield is where generated video and stills are made. Claude calls it directly through the Higgsfield MCP tools (Claude Code, the desktop app, or claude.ai with the Higgsfield connector). A person can do the same steps on higgsfield.ai.

**Every paid call waits for the money rule in the skill's step 5:** a quote, the person's yes in words to that price, then a line in `assets.md`. Steps 1 to 3 and 5 below are free; step 4 uploads but does not generate.

## The tools, in order

| Step | Tool | Notes |
|---|---|---|
| 1. Balance and plan | `balance` | Credits and plan. Write both in the checkpoint, next to the price line. Check it live; never copy a number from an old page. |
| 2. Model limits | `models_explore` with `action: "get"`, `model_id` | Durations, resolutions, media roles. Check before writing the spec if a model is new. |
| 3. Destination | `get_preferences` | Once, before the first generation. If `auto_create_project` is false, generate without a folder. |
| 4. Upload media | `media_upload` (filenames), then `curl -X PUT -H "Content-Type: <type>" --data-binary @<file> '<upload_url>'` from the shell, then `media_confirm` with `type` and `media_id` | One call can take up to 20 files. Write each media id into `uploads.json` against the spec's asset name. Upload only your own files and the reference clips; never a customer's or member's photo. Run each `curl` as its own command. |
| 5. Quote | `estimate_video_cost` or `estimate_image_cost` with the exact params | Returns credits and a `quote_ref`. Generate exactly the quoted request with `params: {"ref": "<quote_ref>"}`. |
| 6. Generate | `generate_video` (one request, `count` 1 to 4 takes) or `generate_video_batch` (2 to 12 different requests) | Only after a yes to the quoted price. Pass `context`: one short sentence on the goal. |
| 7. Wait | `jobs_wait` with the job ids, `timeout_seconds` up to 15 | Call again until `all_terminal`. MAGI-2 took 3 to 25 minutes per clip in our tests. Do not resubmit a job that is still running, and do not wait in a loop: give the job id and check when asked. |
| 8. Fetch | `curl -o <work>/out/<post id>/gen/<gen>-<take>.mp4 '<result_url>'` | Then the quality checks below, then record the spend. |

`spec_check.py spec.json --payload uploads.json` prints the params for steps 5 and 6, so nothing is typed by hand.

**On higgsfield.ai by hand:** Create, then Video, pick the model, upload the same images and clips with the same roles, paste the prompt, set duration, resolution and 9:16, and generate one take first.

## Models (prices checked in December 2026, credits per second of output)

| Model | id | Credits / s | Lengths | Speech | Use it for |
|---|---|---|---|---|---|
| MAGI-2 (Sand AI) | `magi_2` | 2.5 at 1080p (only) | 4 to 30 s | Yes, with lip sync | Dialogue, long takes with cuts inside, one character across shots. The default for speech. |
| Seedance 2.5 (ByteDance) | `seedance_2_5` | 3 at 480p, 7 at 720p, 16 at 1080p (8 s at 720p quoted 56) | 4 to 30 s | Yes | The best quality, and about 3 times MAGI-2 at 720p. Hero shots and storyboard passes only. `draft: true` makes a 480p draft to finalize later. `mode: "omni_reference"` to use any media. |
| Seedance 2.5 Flash (ByteDance) | `seedance_2_5_flash` | 2 at 480p, 5 at 720p (quoted with no media attached) | 4 to 30 s, whole seconds | Yes | The cheaper Seedance. Takes your still as `start_image` plus the reference clip as `video_references` (up to 5; images up to 10): use it to copy a reference's camera move. `mode: "omni_reference"` for any media. A video reference may add to the price: quote the exact request. |
| Cinema Studio 4.0 | `cinematic_studio_video_4_0` | 7 at 720p | 4 to 30 s | Yes | Camera, lens, era and lighting controls. |
| Kling 4.0 Flash | `kling_4_0_flash` | 1.5 at 720p | 3 to 20 s | No | The cheapest scene model, from your still. Cannot copy a reference move (video references only in `video-edit` mode). |
| Wan 2.6 | `wan2_6` | 2 at 1080p | 5, 10, 15 s | No | Cheap atmosphere b-roll with no speech. |
| MiniMax H3 Max | `minimax_h3_max` | 2.5 at 768p | 5 to 15 s | No | Fast drafts. |
| GPT Image 2.6 | via `generate_image` | about 0.75 a still | n/a | n/a | Stills: an actor still, a matched still per shot, the real product in a scene from a real photo. |

Prices change. `spec_check.py` holds this table for planning; the quote in step 5 is the price. Use only these model ids, as written; check any other with `models_explore` before it goes in a spec. **Price from each shot's real minimum length:** MAGI-2 clips are at least 4 s, so a 2 s shot still costs 10 credits (one plan priced at 37.5 had to be corrected to 47.5 for this).

**Media roles.** MAGI-2: `image_references` (up to 10), `video_references` (up to 5, each 2 to 30 s, 30 s in total), `audio_references` (up to 5), or a `start_image` (and optional `end_image`) but **not both a start image and references**. Seedance 2.5: up to 30 images in total, 10 videos, 10 audio clips, start and end frames, all in `omni_reference` mode.

## Prompt rules

1. **One clip, one or two actions, one camera move.** Long scenes go in time ranges: "0-2s: the phone rings; 2-4s: he waves it away without looking."
2. **Dialogue is quoted, with who says it, how and when:** `5-7.5s: a woman's voice, muffled through the phone, says: "Is there a Sam at this table?"`. MAGI-2 then voices it and syncs the lips. The words are written in your voice.
3. **Never ask for a voice without its words.** "A faint voice from the phone" makes the model invent mumbling. Write every spoken line first. For an off-screen voice, make the video with ambience only and lay the voice on in the edit.
4. **Identity from your own image, never from the reference.** Give your actor still as an `image_references` and write: "Take the face and wardrobe only from the image reference; do not copy the face, hair or body of the person in the video reference."
5. **One reference clip per shot** (from `clips/`), not the whole reel. The whole first 10 s as one reference once copied the reference's actor into a wide shot, and a phone maker's logo with him. The close-up, where our own subject filled the frame, was right.
6. **To copy framing, go through a matched still.** MAGI-2 given a video reference and an image reference copies the image's framing and ignores the clip (10 credits lost finding this out). Make one still per shot from the reference frame plus your actor (GPT Image 2.6), check it side by side with the reference frame, then make the video from that still as the `start_image`. For a shot-for-shot copy, the reference clips themselves (or motion control) carry the camera moves; text and stills alone give only the mood.
7. **Continuity across stills.** In every still, pass the first approved scene as a wardrobe reference next to the face (same clothes, glasses, hair). Face-only references drifted across 9 stills.
8. **Say what to match:** "Match the video reference for camera, framing, blocking, body language, pacing, lighting and grade."
9. **Ask for naturalness:** "natural micro-movements, no posing, no looking at camera". Text-only prompts gave a stiff, frontal, posed shot; the same scene with a reference clip came out relaxed.
10. **Always end with:** "No music. No on-screen text, captions, logos, scores or product screens." Music, captions, results and the product's own screens go on in the edit.
11. **The real product is never generated from nothing.** Make the frame with GPT Image 2.6 from a real photo or a render of the final print file, check every printed word against the real thing, then animate it as a `start_image`. A screen in a hand: film the real screen, or generate the hand only and lay the recording in the edit. If a generated product drifts, any result the product gave for the original no longer belongs to it.
12. **The reference carries its props and body in.** With a video reference, MAGI-2 copied falling paper, wrongly coloured objects and the reference actor's hand tattoos. Write: "Ignore the objects held in the video reference. No tattoos. No text, logos or phone screens." Add your own blocks (colours, props) from your brand notes.
13. **Period sets drift modern.** Name what must not appear: "no computers, no modern phones, no brand logos".
14. **Pace the words:** about 2 s on the clock for each spoken line. Ten lines in 16 s played rushed; 20 s was right.
15. **One voice per speaker.** MAGI-2 makes a new voice for every take. A `start_image` cannot be combined with `audio_references`, so a take started from a frame gets a new voice. For a new line by someone already on screen, give their own lines from the earlier take as `audio_references` (2 s or more) and the shot as a `video_references`, or make the whole speech in one take.

## Quality checks on every take

Run these before showing a take, and write the result in `assets.md`:

1. **Frames.** `ffmpeg -i take.mp4 -vf "fps=2,scale=240:-1,tile=10x2" sheet.jpg` and look at every frame.
2. **People.** Never the reference's actor or any real person. An AI person only with the person's recorded yes, the same approved face across takes, and labelled.
3. **Words.** Transcribe: every line word for word, the right speaker. The lips match (look at the frames around each line). No invented mumbling.
4. **Text, logos and screens.** No invented text that will read on screen, no brand logos, no made-up product screen or result, nothing modern in a period set.
5. **The product.** Every printed word and shape matches the real product. Reject the take if anything drifts.
6. **Never list.** Nothing on your never list.
7. **Continuity.** Wardrobe, props and light match the shots on either side in the timeline.
8. **Format.** 1080x1920 (or the spec's size), the right length, sound present when the spec has dialogue.

A take that fails is a retake only after the person says yes; say what you will change in the prompt and the price.

## Spend record

Keep one row per paid step in the post's `assets.md`: date, post, what, model, credits, who said yes. What the first reels made with this method cost, and why: [lessons.md](lessons.md).
