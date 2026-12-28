---
name: one-more-step-video
description: >
  One More Step's own Hebrew video editor. Turns a raw phone clip of someone talking to the camera into a finished
  9:16 reel: tight cuts, Hebrew captions, titles and scenes that land on the spoken word, real screenshots, a closing
  call. Can first measure a reel the user likes and edit in that rhythm. Transcribes on this computer. Shows a cutting
  plan and test frames, and waits for a yes before the full render. Use whenever the user wants to edit a video or
  reel, cut silences or repeats, add Hebrew captions or animations over a talking head, make a customer testimonial,
  a selfie reel, a clip from a webinar, a before-and-after screen demo, or copy the editing style of a reel they like.
  Hebrew triggers: "תערוך לי סרטון", "תערוך לי ריל", "עריכת וידאו", "תוסיף כתוביות", "תחתוך שקטים",
  "סרטון המלצה", "ריל מסלפי", "בסגנון של הסרטון הזה", "הסקיל שלנו לעריכה". Not for animation without a filmed
  person, and not for landing pages.
---

# One More Step video

A viewer decides in the first second and leaves at the first dull one. So: the strongest sentence comes first, every
pause that says nothing goes, and what is on screen always shows what is being said right now. An effect that does not
explain anything is noise.

Talk to the user in short, plain Hebrew. Most are not technical: say "חיתוך", "כתובית", "תמונה לבדיקה", not file names.

## The way it works
`R="python <this skill>/scripts/reel.py"` (`python3` on a Mac). Each step writes files into the project folder; nothing touches the original.

1. **Tools.** `$R doctor`. If something is missing, say in one sentence what it is and its size, and install only
   after a yes. Details: `references/setup.md`.
2. **Style.** Did they send a reel they like? `$R measure REEL STYLE_DIR`, look at both sheets, and write what you
   see: `references/learn-a-style.md`. Otherwise use the house style in `references/style.md`.
3. **Start.** `$R new DIR CLIP`, look at `grid.png`, note the face. `$R transcribe DIR --names "names and brands"`.
4. **Cutting plan.** Read the whole transcript. Pick the type in `references/video-types.md` and the opening in
   `references/hooks.md`. Show the user, in Hebrew: how it opens, what goes out and why, how long it will be.
   **Wait for a yes.** Never put words in their mouth, and never reorder sentences so the meaning changes.
5. **Cut.** Write `keep` in `plan.json`, then `$R cut DIR`. Transcribe `public/voice.wav` again and compare: a
   repeated, clipped or missing word means the ranges are wrong. Fix this before drawing anything.
6. **Pictures.** Fill in shots, titles, big lines and scenes (`references/plan.md`), then `$R build DIR` until there
   are no `!` warnings you cannot explain. Read every caption. A wrong word on screen is a failed video.
7. **Test frames.** `$R stills DIR 0,1.5,...` with one time inside every scene. Look first, fix, and only then show.
   **Wait for a yes.**
8. **Render.** `$R render DIR --draft` for movement, then `$R render DIR`. Every line must say PASS. Open the sheet
   and look at every second. Versions are kept as v1, v2, and nothing is overwritten.
9. **Keep what you learned.** When the user corrects something, write it into the style file of this style, so the
   same correction is never needed twice.

Several clips to edit? Finish one, get a yes, and only then do the others in the same look.

## Rules that came from rejected edits
- Straight cuts. No whoosh and no hit on a cut: it pulls the ear away from the speaker.
- Real logos and real screenshots, as files. A drawn stand-in looks cheap. No file? Write the name as text.
- The face is never covered, and a caption never sits on the mouth.
- The first frame already has a title and an object in it, and speech starts right away.
- A line moves to the front only if it is a full thought by itself and clearly stronger than the original opening.
- One accent colour. Something new appears about every 1.5 to 2 seconds, and nothing stands still for over 5.
- Numbers, results and promises on screen come only from what was said or what the user confirmed.
- A customer's video needs that customer's agreement. Do not change what they said about the result.
- Publishing, uploading and sending are the user's to do or to approve, each time.
