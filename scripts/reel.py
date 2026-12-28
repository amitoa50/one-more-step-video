#!/usr/bin/env python3
"""One More Step video: from a phone clip to a finished Hebrew reel.

  reel.py doctor                          what is installed, what is missing
  reel.py new DIR CLIP                    make a project folder, copy the clip into it as 1080x1920, 30 fps
  reel.py transcribe DIR [--names "..."]  Hebrew words with times -> words.json and transcript.txt (numbered words)
  reel.py cut DIR                         plan.json "keep" -> tight voice track and speaker video
  reel.py build DIR                       plan.json -> props.json (word numbers become frames), prints the captions
  reel.py stills DIR 1.5,4                test frames in one picture
  reel.py render DIR [--draft]            the finished reel, then `check`
  reel.py check FILE                      size, sound level, black, frozen, silences, one-picture-per-second sheet
  reel.py measure CLIP OUT_DIR            measure a reel you like: cuts, pauses, sound, sheets to look at
"""
import argparse, json, os, re, shutil, subprocess, sys, wave
from pathlib import Path

try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
os.environ.setdefault('HF_HUB_DISABLE_SYMLINKS_WARNING', '1')
SKILL = Path(__file__).resolve().parent.parent
HOME = Path(os.environ.get('OMS_VIDEO_HOME', Path.home() / '.one-more-step-video'))
ENGINE = HOME / 'engine'
FPS = 30
MODEL = 'ivrit-ai/whisper-large-v3-turbo-ct2'


def die(msg): print('FAIL', msg); sys.exit(1)
def run(cmd, **k): return subprocess.run([str(c) for c in cmd], **k)
def load(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p, d): Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')


def ff(*a, **k):
    r = run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *a], capture_output=True, **k)
    if r.returncode: die('ffmpeg: ' + r.stderr.decode('utf-8', 'replace')[-600:])
    return r.stdout


def fflog(*a):
    return run(['ffmpeg', '-hide_banner', '-nostats', *a, '-f', 'null', '-'], capture_output=True).stderr.decode('utf-8', 'replace')


def probe(f):
    r = run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate:format=duration', '-of', 'json', f], capture_output=True)
    if r.returncode: die(f'cannot read {f}')
    j = json.loads(r.stdout); v = next((s for s in j['streams'] if s['codec_type'] == 'video'), None)
    if not v: die(f'no picture in {f}')
    return v['width'], v['height'], float(j['format']['duration']), any(s['codec_type'] == 'audio' for s in j['streams'])


def audio(f, sr):
    import numpy as np
    return np.frombuffer(ff('-i', f, '-vn', '-ac', '1', '-ar', sr, '-f', 'f32le', '-'), np.float32)


def level(a, sr):
    """loudness every 5 ms in dB, and the level of clear speech"""
    import numpy as np
    h = sr // 200; n = len(a) // h
    e = 10 * np.log10((a[:n * h].reshape(n, h) ** 2).mean(1) + 1e-10)
    e = np.convolve(e, np.ones(3) / 3, 'same')
    return e, float(np.percentile(e, 85))


def quiet(e, ref, drop, least):
    """silent stretches as (start, end) in 5 ms steps"""
    out, i, n = [], 0, len(e)
    while i < n:
        if e[i] < ref - drop:
            j = i
            while j < n and e[j] < ref - drop: j += 1
            if j - i >= least: out.append((i, j))
            i = j
        else: i += 1
    return out


# ------------------------------------------------------------------ setup
def npx():
    p = shutil.which('npx.cmd') or shutil.which('npx')
    return p or die('Node.js is missing (nodejs.org, version 20 or newer)')


def cmd_doctor(_):
    ok = True
    def line(good, name, hint):
        nonlocal ok; ok &= bool(good); print('ok  ' if good else 'MISSING', name, '' if good else '-> ' + hint)
    line(sys.version_info >= (3, 9), f'Python {sys.version.split()[0]}', 'Python 3.9 or newer')
    for m, why in (('numpy', 'pip install numpy'), ('faster_whisper', 'pip install faster-whisper (Hebrew transcription on this computer)')):
        try: __import__(m); line(True, m, '')
        except Exception: line(False, m, why)
    for t in ('ffmpeg', 'ffprobe'): line(shutil.which(t), t, 'install FFmpeg and open a new terminal')
    line(shutil.which('npx'), 'Node.js', 'nodejs.org, version 20 or newer')
    line((ENGINE / 'node_modules' / 'remotion').exists(), f'engine at {ENGINE}', f'copy {SKILL / "engine"} there and run "npm install" inside it')
    print('ready' if ok else 'not ready'); sys.exit(0 if ok else 1)


def sync_engine():
    if not (ENGINE / 'node_modules' / 'remotion').exists(): die('the engine is not installed. Run: reel.py doctor')
    shutil.copytree(SKILL / 'engine' / 'src', ENGINE / 'src', dirs_exist_ok=True)
    for f in ('tsconfig.json', 'stills.mjs'): shutil.copy2(SKILL / 'engine' / f, ENGINE / f)


# ------------------------------------------------------------------ project
def cmd_new(a):
    d = Path(a.dir); clip = Path(a.clip)
    if not clip.exists(): die(f'no such file: {clip}')
    if (d / 'source.mp4').exists(): die(f'{d} already has a project. Choose another name')
    (d / 'public').mkdir(parents=True, exist_ok=True)
    w, h, dur, snd = probe(clip)
    if not snd: die('the clip has no sound')
    ff('-i', clip, '-vf', f'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps={FPS},setsar=1', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-g', '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-af', 'aresample=async=1:first_pts=0', d / 'source.mp4')
    ff('-ss', min(2, dur / 2), '-i', d / 'source.mp4', '-frames:v', '1', '-vf', 'drawgrid=w=108:h=120:t=2:c=yellow@0.6', d / 'grid.png')
    print(f'{w}x{h}, {dur:.1f}s -> {d / "source.mp4"}')
    if w > h: print('! landscape clip: the sides were cropped. Check the face in grid.png')
    print('look at grid.png (a line every 108 px across, 120 px down): write face.x (middle of the face), face.hair (top of the hair) and face.chin in plan.json')


def cmd_transcribe(a):
    from faster_whisper import WhisperModel
    d = Path(a.dir)
    try: m = WhisperModel(MODEL, device='cpu', compute_type='int8', local_files_only=True)
    except Exception:
        if not a.download: die(f'the Hebrew model is not on this computer yet (1.6 GB, {MODEL}). After a yes from the user, run again with --download')
        m = WhisperModel(MODEL, device='cpu', compute_type='int8')
    segs, _ = m.transcribe(audio(d / 'source.mp4', 16000), language='he', word_timestamps=True, beam_size=5, condition_on_previous_text=False, initial_prompt=a.names or None)
    W, lines = [], []
    for s in segs:
        row = []
        for w in s.words or []:
            row.append(f'{len(W)}:{w.word.strip()}'); W.append([round(w.start, 3), round(w.end, 3), w.word.strip()])
        if row: lines.append(f'[{s.start:6.1f}] ' + ' '.join(row)); print(lines[-1], flush=True)
    if not W: die('no speech was found')
    save(d / 'words.json', W); (d / 'transcript.txt').write_text('\n'.join(lines), encoding='utf-8')
    gaps = [(W[i][1], W[i + 1][0], i) for i in range(len(W) - 1) if W[i + 1][0] - W[i][1] > .6]
    print('\nlong pauses (cut removes them):', ', '.join(f'after word {i} ({y - x:.1f}s)' for x, y, i in gaps) or 'none')


# ------------------------------------------------------------------ cut
def keep_ranges(plan, W):
    K = plan.get('keep') or [[0, len(W) - 1]]
    for r in K:
        if len(r) != 2 or not 0 <= r[0] <= r[1] < len(W): die(f'keep range {r} does not exist (words are 0-{len(W) - 1})')
    return K


def cmd_cut(a):
    import numpy as np
    d = Path(a.dir); W = load(d / 'words.json'); plan = load(d / 'plan.json'); src = d / 'source.mp4'
    x48 = audio(src, 48000); e, ref = level(x48, 48000); N = len(e); loud = e > ref - 24
    segs = []                                              # [source start, source end, pause after] in 5 ms steps
    for ri, (i, j) in enumerate(keep_ranges(plan, W)):
        # borders: the quietest spot between the kept word and its neighbour, then up to the voice itself
        lo = int(W[i - 1][1] * 200) if i else 0
        s = int(W[i][0] * 200); lo = max(min(lo, s), s - 30, 0); s = lo + int(np.argmin(e[lo:s + 5]))
        hi = int(W[j + 1][0] * 200) if j + 1 < len(W) else N
        t = int(W[j][1] * 200); hi = min(max(hi, t), t + 50, N); t0 = max(s + 4, t - 8); t = t0 + int(np.argmin(e[t0:hi])) if hi > t0 else t
        while s < t - 8 and not loud[s + 6]: s += 1
        while t > s + 8 and not loud[t - 12]: t -= 1
        # silences inside a range are shortened to about 100 ms
        cur = s
        for p, q in quiet(e[s:t], ref, 24, 24):
            p += s; q += s
            if p <= s + 8 or q >= t: continue
            segs.append([cur, p + 11, 0]); cur = q - 9
        segs.append([cur, t, 18])                          # 90 ms of air between ranges
    segs[-1][2] = 60
    out, o = [], 0
    for p, q, g in segs: out.append(dict(src=[p / 200, q / 200], out=o / 200, gap=g / 200)); o += q - p + g
    dur = o / 200; frames = round(dur * FPS)
    # voice: 6 ms fades at every join, room noise is left out of the gaps on purpose (they are under 100 ms)
    v = np.zeros(int(dur * 48000) + 1, np.float32); r = np.linspace(0, 1, 288)
    for s in out:
        z = x48[int(s['src'][0] * 48000):int(s['src'][1] * 48000)].copy(); z[:288] *= r; z[-288:] *= r[::-1]
        k = int(s['out'] * 48000); v[k:k + len(z)] += z[:len(v) - k]
    with wave.open(str(d / 'public' / 'voice.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((np.clip(v, -1, 1) * 32767).astype('<i2').tobytes())
    # picture: exact frames of every piece, joined by one encoder
    enc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', '-g', '15', '-pix_fmt', 'yuv420p', str(d / 'public' / 'speaker.mp4')], stdin=subprocess.PIPE)
    size = 1080 * 1920 * 3 // 2; done = 0
    for n, s in enumerate(out):
        end = round(out[n + 1]['out'] * FPS) if n + 1 < len(out) else frames; need = end - done
        if need < 1: continue
        raw = ff('-ss', f"{max(0, round(s['src'][0] * FPS) / FPS - .001):.4f}", '-i', src, '-frames:v', need, '-an', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-')
        got = len(raw) // size
        if not got: die(f'no picture at {s["src"][0]:.2f}s')
        enc.stdin.write(raw[:got * size])
        for _ in range(need - got): enc.stdin.write(raw[(got - 1) * size:got * size])
        done = end
    enc.stdin.close()
    if enc.wait(): die('the speaker video was not written')
    save(d / 'cut.json', dict(dur=dur, frames=frames, keep=keep_ranges(plan, W), segs=out))
    print(f'{probe(src)[2]:.1f}s -> {dur:.1f}s, {len(out)} pieces'); print('listen to public/voice.wav, or transcribe it again: a repeated or clipped word means the keep list is wrong')


# ------------------------------------------------------------------ build
STICK = {'את', 'של', 'עם', 'על', 'כל', 'גם', 'לא', 'אם', 'או', 'מה', 'זה', 'אז', 'כי', 'יש', 'אני', 'הוא', 'היא', 'אתם', 'איך', 'ב', 'ל'}
FRAMES = {'at', 'end', 'cut', 'nowAt', 'winAt', 'done'}   # scene fields that hold a word number


def cmd_build(a):
    d = Path(a.dir); plan = load(d / 'plan.json'); W = load(d / 'words.json'); C = load(d / 'cut.json'); F = C['frames']
    if keep_ranges(plan, W) != C['keep']: die('"keep" changed after the last cut. Run: reel.py cut')
    fix = {int(k): v for k, v in plan.get('fix', {}).items()}
    out = {}                                               # word number -> its frames in the finished reel
    for i, j in C['keep']:
        for w in range(i, j + 1):
            ps = []
            for s in C['segs']:
                x, y = max(W[w][0], s['src'][0]), min(W[w][1], s['src'][1])
                if y - x > .02: ps.append((s['out'] + x - s['src'][0], s['out'] + y - s['src'][0]))
            if not ps:                                     # the model gave the word almost no time: place it at the nearest kept moment
                m = (W[w][0] + W[w][1]) / 2; s = min(C['segs'], key=lambda s: max(s['src'][0] - m, m - s['src'][1], 0))
                t = s['out'] + min(max(m, s['src'][0]), s['src'][1]) - s['src'][0]; ps = [(t, t)]
            if w not in out: out[w] = (round(ps[0][0] * FPS), max(round(ps[-1][1] * FPS), round(ps[0][0] * FPS) + 1))
    order = sorted(out, key=lambda w: out[w][0])
    if not order: die('no words left after the cut')
    def fr(w, what):
        if w == 'end': return F
        if not isinstance(w, int): die(f'{what}: expected a word number, got {w!r}')
        if w not in out: die(f'{what}: word {w} ("{W[w][2] if 0 <= w < len(W) else "?"}") was cut out or does not exist')
        return 0 if w == order[0] else out[w][0]
    def span(x, what): return dict(a=fr(x['from'], what), b=fr(x['to'], what) if 'to' in x else None)
    def close(l):                                          # an open end runs until the next item, or to the end
        l.sort(key=lambda x: x['a'])
        for i, x in enumerate(l):
            nxt = l[i + 1]['a'] if i + 1 < len(l) else F
            x['b'] = min(x['b'], nxt) if x['b'] is not None else nxt
        return [x for x in l if x['b'] > x['a']]
    shots = [dict(k=s[0], a=fr(s[1], 'shots'), b=None) for s in plan.get('shots', [['full', order[0]]])]
    if any(s['k'] not in ('split', 'full') for s in shots): die('shots: only "split" or "full"')
    shots = close(shots)
    if shots[0]['a']: die('the first shot must start at the first kept word')
    texts = lambda k: close([dict(span(x, k), l1=x.get('l1', ''), l2=x['l2']) for x in plan.get(k, [])])
    titles, big = texts('titles'), texts('big')
    def deep(v, k, what):
        if isinstance(v, dict): return {q: deep(z, q, what) for q, z in v.items()}
        if isinstance(v, list): return [deep(z, None, what) for z in v]
        return fr(v, f'{what}.{k}') if k in FRAMES else v
    names = set(re.findall(r'(\w+): [A-Z]\w+', (SKILL / 'engine/src/scenes.tsx').read_text(encoding='utf-8').split('export const SCENES')[1].split('= {')[1]))
    scenes = []
    for s in plan.get('scenes', []):
        if s.get('type') not in names: die(f'unknown scene {s.get("type")!r}. Known: {", ".join(sorted(names))}')
        body = {k: v for k, v in s.items() if k not in ('from', 'to')}
        for src in re.findall(r'"src": "([^"]+)"', json.dumps(body, ensure_ascii=False)):
            if not (d / 'public' / src).exists(): die(f'missing file: public/{src}')
        scenes.append({**deep(body, None, f'scene {s["type"]}'), **span(s, f'scene {s["type"]}')})
    scenes = close(scenes)
    # captions: up to 3 short words, broken at pauses, punctuation and shot changes, never left hanging on a small word
    edges = {s['a'] for s in shots} | {b['a'] for b in big} | {b['b'] for b in big}; caps, cur = [], []
    def flush():
        if cur: caps.append(dict(a=out[cur[0]][0], b=out[cur[-1]][1], t=' '.join(word(w) for w in cur).strip(' ,.'))); cur.clear()
    word = lambda w: fix.get(w, W[w][2]).strip()
    shown = [w for w in order if word(w)]                   # a word fixed to "" is hidden
    ends = lambda w: word(w)[-1] in '.,?!'
    for n, w in enumerate(shown):
        nxt = shown[n + 1] if n + 1 < len(shown) else None
        if cur and (out[w][0] - out[cur[-1]][1] > 6 or any(out[cur[-1]][0] < x <= out[w][0] for x in edges)): flush()
        cur.append(w); t = ' '.join(word(q) for q in cur); last = word(w).strip('.,?!')
        lonely = nxt and (ends(nxt) or n + 2 == len(shown)) and len(t) + len(word(nxt)) < 24   # do not leave one word alone
        if ends(w) or (len(cur) >= 3 or len(t) >= 13) and last not in STICK and not lonely or len(cur) >= 5: flush()
    flush()
    for i, c in enumerate(caps):
        nxt = caps[i + 1]['a'] if i + 1 < len(caps) else F; c['b'] = nxt if nxt - c['b'] < 20 else c['b'] + 8
    caps[0]['a'] = 0
    th = {'bg': '#1B1614', 'accent': '#D97757', 'hot': '#E88A63', **plan.get('theme', {})}; face = plan.get('face')
    if not face or not {'x', 'hair', 'chin'} <= set(face): die('plan.json needs "face": {"x": .., "hair": .., "chin": ..}. Read the numbers from grid.png')
    save(d / 'props.json', dict(data=dict(dur=F, theme=th, face=face, shots=shots, caps=caps, big=big, titles=titles, scenes=scenes)))
    print(' | '.join(f'{c["a"] / FPS:.1f} {c["t"]}' for c in caps)); warn = []
    warn += [f'caption "{c["t"]}" shows for only {(c["b"] - c["a"]) / FPS:.2f}s' for c in caps if c['b'] - c['a'] < 8]
    for s in shots:
        if s['k'] == 'split':
            t = s['a']
            for x in scenes:
                if x['b'] <= s['a'] or x['a'] >= s['b']: continue
                if x['a'] - t > 20: warn.append(f'empty stage {t / FPS:.1f}-{x["a"] / FPS:.1f}s')
                t = max(t, x['b'])
            if s['b'] - t > 20: warn.append(f'empty stage {t / FPS:.1f}-{s["b"] / FPS:.1f}s')
        if s['b'] - s['a'] > 12 * FPS: warn.append(f'one shot for {(s["b"] - s["a"]) / FPS:.0f}s ({s["a"] / FPS:.1f}s)')
    print(f'\n{F / FPS:.1f}s, {len(shots)} shots, {len(scenes)} scenes, {len(caps)} captions'); [print('!', w) for w in warn]


# ------------------------------------------------------------------ pictures and render
def remotion(d, *args):
    sync_engine()
    r = run([npx(), 'remotion', *args, f'--props={(d / "props.json").resolve()}', f'--public-dir={(d / "public").resolve()}', '--log=error', '--timeout=120000'], cwd=ENGINE, capture_output=True)
    if r.returncode: die('render: ' + re.sub(r'\x1b\[[0-9;]*m', '', (r.stderr + r.stdout).decode('utf-8', 'replace'))[-1500:])


def cmd_stills(a):
    d = Path(a.dir); F = load(d / 'props.json')['data']['dur']; t = d / 'stills'; shutil.rmtree(t, ignore_errors=True); t.mkdir()
    fr = [min(F - 1, max(0, round(float(x) * FPS))) for x in a.seconds.split(',')]
    sync_engine(); r = run(['node', 'stills.mjs', (d / 'props.json').resolve(), (d / 'public').resolve(), t.resolve(), ','.join(map(str, fr))], cwd=ENGINE, capture_output=True)
    if r.returncode or len(list(t.glob('*.png'))) < len(fr): die('stills: ' + (r.stderr + r.stdout).decode('utf-8', 'replace')[-1500:])
    c = min(5, len(fr)); ff('-i', t / '%02d.png', '-vf', f'scale=432:-1,tile={c}x{-(-len(fr) // c)}:padding=8', '-frames:v', '1', d / 'stills.png'); print(d / 'stills.png')


def cmd_render(a):
    d = Path(a.dir); out = d / 'out'; out.mkdir(exist_ok=True); n = 1
    while (out / f'v{n}.mp4').exists() or (out / f'v{n}_draft.mp4').exists(): n += 1
    raw = d / 'raw.mp4'; raw.unlink(missing_ok=True)
    remotion(d, 'render', 'src/index.ts', 'reel', str(raw.resolve()), '--muted', '--codec=h264', '--pixel-format=yuv420p', '--color-space=bt709', f'--concurrency={a.workers}', *(['--scale=0.5', '--crf=26'] if a.draft else ['--crf=18']))
    f = out / f'v{n}{"_draft" if a.draft else ""}.mp4'
    voice = d / 'public' / 'voice.wav'                     # straight from the cut: the renderer's own track runs about 40 ms late
    m = fflog('-i', voice, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json'); j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    ff('-i', raw, '-i', voice, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={j["input_i"]}:measured_TP={j["input_tp"]}:measured_LRA={j["input_lra"]}:measured_thresh={j["input_thresh"]}:offset={j["target_offset"]}', '-ar', '48000', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', f)
    raw.unlink(); print(f); check(f, a.draft)


def check(f, draft=False):
    w, h, dur, snd = probe(f); bad = 0
    def line(ok, t): nonlocal bad; bad += not ok; print('PASS' if ok else 'FAIL', t)
    line((w, h) == ((540, 960) if draft else (1080, 1920)), f'size {w}x{h}'); line(snd, 'has sound')
    log = fflog('-i', f, '-vf', 'blackdetect=d=0.1:pix_th=0.05,freezedetect=n=0.0005:d=2.5', '-af', 'ebur128,silencedetect=n=-45dB:d=0.4')
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', log)[-1]); line(abs(I + 14) < 1.5, f'loudness {I} LUFS (target -14)')
    b = re.findall(r'black_start:([\d.]+)', log); line(not b, f'black frames {b or "none"}')
    z = re.findall(r'freeze_start: ([\d.]+)', log); line(not z, f'frozen picture {z or "none"}')
    s = [x for x in re.findall(r'silence_start: ([\d.]+)', log) if float(x) < dur - .8]; line(not s, f'silence over 0.4s {s or "none"}')
    n = int(dur) + 1; sheet = Path(f).with_suffix('.sheet.png'); ff('-i', f, '-vf', f'fps=1,scale=216:-1,tile=10x{-(-n // 10)}', '-frames:v', '1', sheet)
    print('look at', sheet); return bad


def cmd_check(a): sys.exit(1 if check(a.file) else 0)


def cmd_measure(a):
    import numpy as np
    f, d = Path(a.clip), Path(a.out); d.mkdir(parents=True, exist_ok=True); w, h, dur, snd = probe(f)
    cuts = [float(x) for x in re.findall(r'pts_time:([\d.]+)', fflog('-i', f, '-vf', f"scale=270:-2,select='gt(scene,{a.scene})',showinfo", '-an'))]
    L = np.diff([0, *cuts, dur]); r = dict(file=f.name, seconds=round(dur, 1), size=f'{w}x{h}', cuts=[round(c, 2) for c in cuts], shot_median=round(float(np.median(L)), 2), shot_longest=round(float(L.max()), 2), first_change=round(cuts[0], 2) if cuts else None)
    if snd:
        x = audio(f, 16000); e, ref = level(x, 16000); P = [(q - p) * 5 for p, q in quiet(e, ref, 26, 16)]
        I = re.findall(r'I:\s+(-?[\d.]+) LUFS', fflog('-i', f, '-vn', '-af', 'ebur128')); r.update(speech_starts=round(float(np.argmax(e > ref - 20)) / 200, 2), pauses=len(P), pause_median_ms=float(np.median(P)) if P else None, pause_longest_ms=max(P) if P else None, loudness=float(I[-1]) if I else None)
    save(d / 'measure.json', r); n = min(100, int(dur) + 1)
    ff('-i', f, '-vf', f'fps=1,scale=216:-1,tile=10x{-(-n // 10)}', '-frames:v', '1', d / 'every_second.png'); ff('-t', '3', '-i', f, '-vf', 'fps=4,scale=324:-1,tile=6x2', '-frames:v', '1', d / 'first_3_seconds.png')
    print(json.dumps(r, ensure_ascii=False, indent=1)); print('look at every_second.png and first_3_seconds.png, then write what you see in style.md')


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest='c', required=True)
def add(n, fn, *args):
    p = sp.add_parser(n); p.set_defaults(fn=fn)
    for x, k in args: p.add_argument(x, **k)
add('doctor', cmd_doctor); add('new', cmd_new, ('dir', {}), ('clip', {})); add('transcribe', cmd_transcribe, ('dir', {}), ('--names', {}), ('--download', dict(action='store_true')))
add('cut', cmd_cut, ('dir', {})); add('build', cmd_build, ('dir', {})); add('stills', cmd_stills, ('dir', {}), ('seconds', {})); add('check', cmd_check, ('file', {}))
add('render', cmd_render, ('dir', {}), ('--draft', dict(action='store_true')), ('--workers', dict(type=int, default=2))); add('measure', cmd_measure, ('clip', {}), ('out', {}), ('--scene', dict(type=float, default=.3)))
if __name__ == '__main__': A = ap.parse_args(); A.fn(A)
