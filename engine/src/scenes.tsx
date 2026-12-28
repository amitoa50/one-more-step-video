// Ready scenes. All times are frames (scripts/reel.py turns word numbers into frames).
// The stage runs from y 390 to y 1110. Add a scene here, register it at the bottom, describe it in references/plan.md.
import React from 'react';
import {Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {ac, At, Card, Caret, center, fit, Glow, go, In, sans, Scene, Send, serif, Tick, typed} from './kit';

type P = {s: Scene};
const media = (src: string) => /\.(mp4|webm|mov)$/i.test(src);

const Word: React.FC<P> = ({s}) => <>{s.small ? <At y={560} at={s.a + 2}><div dir="rtl" style={sans(70)}>{s.small}</div></At> : null}<At y={650} at={s.a + 4}><Glow t={s.text} size={fit(s.text, 900, 230)} /></At></>;

const Prompt: React.FC<P> = ({s}) => {
	const f = useCurrentFrame(), k = s.key ? s.text.indexOf(s.key) : -1, t = typed(f, s.text, s.a + 6, s.end ?? s.a + 50);
	const n = k + (s.key ?? '').length;
	return <At y={560} at={s.a + 2}><div dir="rtl" style={{width: 880, background: '#fff', borderRadius: 34, padding: '40px 44px 30px', boxSizing: 'border-box', boxShadow: `0 30px 60px rgba(0,0,0,.5), 0 0 70px ${ac(24)}`}}>
		<div style={{...sans(58, '#1c1714'), lineHeight: 1.3, minHeight: 150}}>{k < 0 ? t : <>{t.slice(0, k)}<span style={{color: 'var(--ac)'}}>{t.slice(k, n)}</span>{t.slice(n)}</>}<Caret /></div>
		<div style={{display: 'flex', justifyContent: 'flex-end', marginTop: 16}}><Send press={(s.end ?? s.a + 50) + 4} /></div>
	</div></At>;
};

const List: React.FC<P> = ({s}) => {
	const n = s.items.length, h = Math.min(150, 690 / n - 22), top = 400 + (700 - n * (h + 22)) / 2;
	return <>{s.items.map((x: any, i: number) => <In key={i} at={x.at} style={{position: 'absolute', left: 100, top: top + i * (h + 22)}}><div dir="rtl" style={{width: 880, height: h, boxSizing: 'border-box', borderRadius: 22, display: 'flex', alignItems: 'center', gap: 28, padding: '0 34px', borderRight: '12px solid var(--ac)', background: 'color-mix(in srgb, var(--bg) 86%, #fff)', boxShadow: '0 18px 34px rgba(0,0,0,.4)'}}>
		{s.numbers ? <span style={serif(h * 0.46, 'var(--hot)')}>{i + 1}</span> : null}<span style={{...sans(fit(x.text, 640, Math.min(56, h * 0.42)))  , flex: 1}}>{x.text}</span>{x.done ? <Tick at={x.done} s={h * 0.45} /> : null}
	</div></In>)}</>;
};

const Count: React.FC<P> = ({s}) => {
	const f = useCurrentFrame(), v = Math.round(interpolate(f, [s.a, s.a + 24], [s.start ?? 0, s.value], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)}));
	return <><At y={520} at={s.a}><div dir="ltr" style={{...serif(330, 'var(--hot)', 700), textShadow: `0 0 60px ${ac(60)}`}}>{s.prefix ?? ''}{v.toLocaleString('en-US')}{s.suffix ?? ''}</div></At>{s.label ? <At y={910} at={s.a + 8}><div dir="rtl" style={sans(fit(s.label, 900, 74))}>{s.label}</div></At> : null}</>;
};

/** two cards; the first one sits on the right, as Hebrew reads. `win` is 1 or 2, lit at `winAt` */
const Compare: React.FC<P> = ({s}) => {
	const f = useCurrentFrame();
	return <>{[s.first, s.second].map((c: any, i: number) => {const on = s.win === i + 1 ? go(f, s.winAt ?? c.at, 10) : 0, off = s.win && s.win !== i + 1 ? go(f, s.winAt ?? c.at, 10) : 0; return (
		<In key={i} at={c.at} style={{position: 'absolute', left: i ? 80 : 560, top: 470}}><div style={{opacity: 1 - off * 0.6}}><Card w={440} h={520} hot={on}><div dir="rtl" style={{...center, flexDirection: 'column', gap: 34, padding: 26, textAlign: 'center'}}><span style={serif(fit(c.title, 370, 84), i || on ? 'var(--hot)' : '#fff')}>{c.title}</span><span style={{...sans(46, '#e9ddd4'), lineHeight: 1.35}}>{c.text}</span></div></Card></div></In>);})}</>;
};

const Chat: React.FC<P> = ({s}) => <>{s.items.map((x: any, i: number) => <In key={i} at={x.at} y={34} style={{position: 'absolute', top: 420 + i * (s.gap ?? 160), ...(x.me ? {right: 100} : {left: 100})}}><div dir="rtl" style={{...sans(fit(x.text, 740, 60), x.me ? '#22120B' : '#1c1714', 600), background: x.me ? 'var(--hot)' : '#fff', borderRadius: x.me ? '40px 40px 10px 40px' : '40px 40px 40px 10px', padding: '22px 42px 26px', whiteSpace: 'nowrap', boxShadow: '0 20px 50px rgba(0,0,0,.45)'}}>{x.text}</div></In>)}</>;

/** something old is crossed out, the new thing takes its place */
const Replace: React.FC<P> = ({s}) => {
	const f = useCurrentFrame(), p = go(f, s.cut, 9), z = fit(s.old, 860, 150);
	return <><At y={520} at={s.a + 2}><div style={{position: 'relative', opacity: 1 - 0.5 * p}}><div dir="rtl" style={{...serif(z), whiteSpace: 'nowrap'}}>{s.old}</div><div style={{position: 'absolute', top: '54%', right: -20, height: 12, borderRadius: 9, width: `calc(${p * 100}% + ${40 * p}px)`, background: 'var(--ac)'}} /></div></At>{s.now ? <At y={760} at={s.nowAt ?? s.cut + 10}><Glow t={s.now} size={fit(s.now, 900, 190)} /></At> : null}</>;
};

const Steps: React.FC<P> = ({s}) => {
	const n = s.items.length, w = 900 / n, f = useCurrentFrame();
	return <>{s.items.map((x: any, i: number) => {const h = 170 + (i * 430) / Math.max(1, n - 1), p = go(f, x.at, 12); return <div key={i} style={{position: 'absolute', right: 90 + i * w, top: 1090 - h * p, width: w - 14, height: h * p, opacity: p, borderRadius: '18px 18px 0 0', background: `linear-gradient(${ac(75)}, ${ac(12)})`, borderTop: '5px solid var(--hot)', boxShadow: `0 -10px 50px ${ac(35)}`}}><div dir="rtl" style={{...sans(fit(x.text, w - 40, 54), '#fff', 600), textAlign: 'center', marginTop: 26, whiteSpace: 'nowrap'}}>{x.text}</div></div>;})}</>;
};

/** real screenshots or clips in a browser or phone frame, one after the other; a tall picture scrolls */
const Screens: React.FC<P> = ({s}) => {
	const f = useCurrentFrame(), phone = s.frame === 'phone', w = phone ? 350 : 920, h = phone ? 720 : 564, bar = phone ? 0 : 46;
	const i = Math.max(0, s.items.reduce((q: number, x: any, k: number) => (f >= x.at ? k : q), 0)), x = s.items[i], end = s.items[i + 1]?.at ?? s.b, p = go(f, x.at + 8, Math.max(1, end - x.at - 12), Easing.inOut(Easing.quad));
	return <div style={{position: 'absolute', left: (1080 - w) / 2, top: phone ? 385 : 455}}><In key={i} at={x.at === s.a ? s.a - 4 : x.at}><div style={{width: w, height: h, borderRadius: phone ? 46 : 22, overflow: 'hidden', background: '#0e0b0a', border: `${phone ? 9 : 2}px solid ${phone ? '#0b0908' : 'rgba(255,255,255,.25)'}`, boxSizing: 'border-box', boxShadow: `0 30px 80px rgba(0,0,0,.6), 0 0 80px ${ac(30)}`}}>
		{bar ? <div style={{height: bar, background: '#2b2422', display: 'flex', alignItems: 'center', gap: 10, paddingLeft: 20}}>{[0, 1, 2].map((k) => <span key={k} style={{width: 14, height: 14, borderRadius: 9, background: '#6b5d56'}} />)}</div> : null}
		<div style={{height: h - bar, overflow: 'hidden', position: 'relative'}}>{media(x.src) ? <Sequence from={x.at} layout="none"><OffthreadVideo muted src={staticFile(x.src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></Sequence> : <Img src={staticFile(x.src)} style={{width: '100%', minHeight: '100%', objectFit: 'cover', position: 'absolute', top: `${p * 100}%`, transform: `translateY(-${p * 100}%)`}} />}</div>
	</div></In></div>;
};

const Cta: React.FC<P> = ({s}) => {
	const f = useCurrentFrame(), t = typed(f, s.word, s.a + 14, s.a + 26);
	return <><At y={390} at={s.a + 2}><div dir="rtl" style={sans(80)}>{s.text ?? 'כתבו בתגובות'}</div></At><At y={510} at={s.a + 5}><Glow t={s.word} size={fit(s.word, 860, 230)} /></At><At y={840} at={s.a + 9}><div dir="rtl" style={{width: 780, height: 128, borderRadius: 99, background: '#fff', display: 'flex', alignItems: 'center', padding: '0 46px 0 28px', boxSizing: 'border-box'}}><span style={{...sans(62, '#1c1714'), flex: 1}}>{t}<Caret /></span><Send press={s.a + 31} s={82} /></div></At></>;
};

export const SCENES: Record<string, React.FC<P>> = {word: Word, prompt: Prompt, list: List, count: Count, compare: Compare, chat: Chat, replace: Replace, steps: Steps, screens: Screens, cta: Cta};
