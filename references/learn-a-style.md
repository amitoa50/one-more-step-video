# Learning a style from a reel they like
Take the rhythm and the principles. Do not take the text, the graphics files, the music or the person.

1. Ask for the file. For a link, use a way the site allows, or ask the user to send the video.
2. `reel.py measure REEL DIR` gives: length, cut times, shot length, first change on screen, when speech starts, pauses
   and loudness. Hard cuts are found well. Soft fades and moving graphics are not, so check against the pictures
   (`--scene 0.2` finds more).
3. Look at `first_3_seconds.png` and `every_second.png`, and write `style.md` in that folder:
   - **Opening:** what is heard and seen in the first second. Question, claim, result?
   - **Frame:** how much of the time the face is on screen, how big, where.
   - **Graphics:** what kind, how many on screen, how long until something new appears.
   - **Text:** words per caption, place, size, weight, colours (pick them from the picture).
   - **Sound:** music, effects, or only voice.
   - **What not to take:** things that work there because of that person or topic.
4. One reel is a taste, three to five are a style. With several, write the middle value and the range.
5. Turn it into a `theme` and shot lengths in `plan.json`. Edit 10 to 15 seconds and show it next to the original:
   "זה הקצב שהתכוונת אליו?"
6. After a yes, keep `style.md`, and use it for every video in this style.
