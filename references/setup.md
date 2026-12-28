# Setup
Checked with `reel.py doctor`. Ask before each install.

| What | Why | Size, roughly |
|---|---|---|
| Python 3.9+, `numpy`, `faster-whisper` | cutting and Hebrew transcription, on this computer | 0.5 GB |
| Model `ivrit-ai/whisper-large-v3-turbo-ct2` | Hebrew words with exact times. `transcribe --download`, once | 1.6 GB |
| FFmpeg | reading and joining video | 0.2 GB |
| Node.js 20+ | runs the picture engine | 0.1 GB |
| The engine | Remotion, with our titles and scenes | 0.6 GB |

Install commands. Windows: `winget install Gyan.FFmpeg`, `winget install OpenJS.NodeJS.LTS`, `winget install
Python.Python.3.12`. Mac: `brew install ffmpeg node python`. Then `python -m pip install numpy faster-whisper`. After
installing, the app has to be closed and opened again, or the new programs are not found.

Engine: copy the skill's `engine` folder to `~/.one-more-step-video/engine` and run `npm install` in it. The first
render also downloads a small browser. The scripts copy `engine/src` there again on every run, so edit scenes in the
skill, not in the copy. `OMS_VIDEO_HOME` moves the folder elsewhere.

Remotion is free for a person or a company of up to 3 people. A larger company needs a licence (remotion.dev/license).
The fonts (Heebo, Frank Ruhl Libre) are open and are loaded from Google at render time, so rendering needs internet.

Tested from zero on Windows 11 with Python 3.12 on 28.12.2026. Not tested on a Mac: say so to a Mac user, and run
`doctor` and one 10-second clip before a long one.

Problems:
- `certificate` errors on install: an antivirus is checking the connection. Do not switch checks off. Explain it to the
  user and use the antivirus's own certificate file.
- Render stops or the computer crawls: `render --workers 1`, and close other programs.
- `source.mp4` is missing the head: the clip was filmed wide and the sides were cropped. Crop by hand with FFmpeg first.
