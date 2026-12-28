import React from 'react';
import {AbsoluteFill, Audio, OffthreadVideo, staticFile, useCurrentFrame} from 'remotion';
import {ac, Data, fit, sans, serif, Stage, Title, Words} from './kit';
import {SCENES} from './scenes';

const TOP = 1300, CAP = 1172;

/** split: scene above, speaker in a box below. full: the speaker fills the frame. Straight cuts, no transition sound. */
export const Reel: React.FC<{data: Data}> = ({data: d}) => {
	const f = useCurrentFrame(), on = <T extends {a: number; b: number}>(l: T[]) => l.find((x) => f >= x.a && f < x.b);
	const split = (on(d.shots) ?? d.shots[d.shots.length - 1]).k === 'split', cap = on(d.caps), big = on(d.big), title = on(d.titles), scene = on(d.scenes), S = scene ? SCENES[scene.type] : null;
	const clamp = (v: number, lo: number, hi: number) => Math.max(lo, Math.min(hi, v)), head = d.face.chin - d.face.hair;
	// the whole head always fits: the box gets narrower, and the close shot less close, when the face is big in the frame
	const k = Math.min(880 / 1080, 540 / head), W = 1080 * k, ZOOM = clamp(860 / head, 1, 1.2), y0 = clamp(260 - d.face.hair * ZOOM, 1920 - 1920 * ZOOM, 0), under = clamp(d.face.chin * ZOOM + y0 + 34, 1240, 1480);
	const video: React.CSSProperties = split
		? {position: 'absolute', left: 0, top: clamp(40 - d.face.hair * k, 620 - 1920 * k, 0), width: W, height: 1920 * k}
		: {position: 'absolute', left: clamp(540 - d.face.x * ZOOM, 1080 - 1080 * ZOOM, 0), top: y0, width: 1080 * ZOOM, height: 1920 * ZOOM};
	return (
		<AbsoluteFill style={{'--bg': d.theme.bg, '--ac': d.theme.accent, '--hot': d.theme.hot, background: d.theme.bg, overflow: 'hidden'} as React.CSSProperties}>
			{split ? <Stage /> : null}
			{split && scene && S ? <S key={scene.type + scene.a} s={scene} /> : null}
			{split && title ? <Title key={title.a} t={title} /> : null}
			<div style={split ? {position: 'absolute', left: (1080 - W) / 2, top: TOP, width: W, height: 1920 - TOP, borderRadius: '30px 30px 0 0', overflow: 'hidden', boxShadow: '0 -10px 70px rgba(0,0,0,.45)'} : {position: 'absolute', inset: 0, overflow: 'hidden'}}>
				<OffthreadVideo muted src={staticFile('speaker.mp4')} style={{...video, filter: d.theme.dim ? `brightness(${1 - d.theme.dim * 0.5}) contrast(${1 + d.theme.dim * 0.3})` : undefined}} />
				{split ? null : <AbsoluteFill style={{background: 'linear-gradient(transparent 55%, rgba(12,8,6,.6) 100%)'}} />}
			</div>
			{big && !split ? <div style={{position: 'absolute', left: 0, right: 0, top: Math.min(under, 1400), textAlign: 'center'}}>
				<Words t={big.l1} at={big.a} style={{...sans(66), textShadow: '0 4px 26px rgba(0,0,0,.8)'}} />
				<Words t={big.l2} at={big.a + 4} style={{...serif(fit(big.l2, 940, 150), 'var(--hot)', 700), textShadow: `0 6px 34px rgba(0,0,0,.75), 0 0 50px ${ac(50)}`}} />
			</div> : cap ? <div dir="rtl" style={{position: 'absolute', left: 60, right: 60, top: split ? CAP : under, textAlign: 'center', ...sans(split ? 56 : 68, '#fff', 600), textShadow: '0 3px 22px rgba(0,0,0,.8), 0 0 6px rgba(0,0,0,.5)'}}>{cap.t}</div> : null}
			<Audio src={staticFile('voice.wav')} />
		</AbsoluteFill>
	);
};
