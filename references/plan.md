# plan.json
Everything is anchored to **word numbers** from `transcript.txt` (`12:קלוד` is word 12). No seconds. When the cut
changes, everything moves with it.

```json
{
  "face": {"x": 590, "hair": 385, "chin": 1330},
  "theme": {"bg": "#1B1614", "accent": "#D97757", "hot": "#E88A63", "dim": 0.4},
  "keep": [[0, 19], [41, 56], [113, 125]],
  "fix": {"26": "", "27": "ל-AI"},
  "shots": [["split", 0], ["full", 4], ["split", 13]],
  "titles": [{"from": 0, "to": 4, "l1": "האם קלוד יודע", "l2": "לייעץ?"}],
  "big": [{"from": 54, "to": 57, "l1": "זה לא", "l2": "תמיד נכון"}],
  "scenes": [{"type": "word", "from": 0, "to": 4, "small": "קלוד בתור", "text": "יועץ"}]
}
```
- `face`: read from `grid.png` (lines every 108 px across, 120 down). Sizes and caption height follow from it.
- `theme`: `hot` is a lighter `accent` for text. `dim` (0 to 0.5) calms a bright room; above 0.4 the face gets dull.
- `keep`: ranges to keep, both ends included, in the order they will be heard. Silences inside are shortened alone.
- `fix`: correct a misheard word. `""` hides it, for joining two halves.
- `shots`: `split` is a scene above and the speaker below, `full` is the speaker on the whole screen.
- `titles` show in split shots, `big` replaces the caption in full shots. `l2` is the coloured line.
- `from` starts on that word, `to` ends when that word begins. No `to`: until the next one, or the end.
  `"to": "end"` is the end of the reel. An anchor must be a word that was kept.

## Scenes
Files go into `DIR/public/` and are named without the folder.

| type | fields | use for |
|---|---|---|
| `word` | `text`, `small` | one word to remember |
| `prompt` | `text`, `key` (coloured part), `end` (typed until this word) | what to write to the AI |
| `list` | `items: [{text, at, done}]`, `numbers` | up to 5 points; `done` draws a tick |
| `count` | `value`, `start` (0 if missing), `prefix`, `suffix`, `label` | a real number |
| `compare` | `first`, `second`: `{title, text, at}`, `win` 1 or 2, `winAt` | two options; `first` is on the right |
| `chat` | `items: [{me, text, at}]`, `gap` | a conversation, up to 4 lines |
| `replace` | `old`, `cut`, `now`, `nowAt` | the old way is crossed out |
| `steps` | `items: [{text, at}]` | a process that climbs, 3 to 5 short words |
| `screens` | `items: [{src, at}]`, `frame`: `phone` or none | real pages and clips; a tall screenshot scrolls. Take computer pages at 16:9 |
| `cta` | `word`, `text` | the closing call |

None fits? Write a new one in `engine/src/scenes.tsx` with the parts in `kit.tsx`, and register it at the bottom. The
stage is y 390 to 1110. Text on one line needs `fit()`, so a long word never runs off the screen.
