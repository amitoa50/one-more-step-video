// Building blocks. Colours are CSS variables, so one theme in the plan recolours the whole reel.
import {loadFont as loadSerif} from '@remotion/google-fonts/FrankRuhlLibre';
import {loadFont as loadSans} from '@remotion/google-fonts/Heebo';
import React from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame} from 'remotion';

export type Span = {a: number; b: number};
export type Scene = Span & {type: string; [k: string]: any};
export type Data = {
	dur: number;
	theme: {bg: string; accent: string; hot: string; dim?: number}; // dim: 0-0.5, calms a bright room, evenly
	face: {x: number; hair: number; chin: number}; // in the 1080x1920 source
	shots: (Span & {k: 'split' | 'full'})[];
	caps: (Span & {t: string})[];
	big: (Span & {l1: string; l2: string})[];
	titles: (Span & {l1: string; l2: string})[];
	scenes: Scene[];
};

const SANS = loadSans('normal', {weights: ['300', '500', '600', '800'], subsets: ['hebrew', 'latin']}).fontFamily;
const SERIF = loadSerif('normal', {weights: ['500', '700'], subsets: ['hebrew', 'latin']}).fontFamily;
export const sans = (size: number, color = '#fff', w = 500): React.CSSProperties => ({fontFamily: SANS, fontWeight: w, fontSize: size, color, lineHeight: 1.2});
export const serif = (size: number, color = '#fff', w = 500): React.CSSProperties => ({fontFamily: SERIF, fontWeight: w, fontSize: size, color, lineHeight: 1.1});
export const ac = (pct: number) => `color-mix(in srgb, var(--ac) ${pct}%, transparent)`;
export const center: React.CSSProperties = {display: 'flex', alignItems: 'center', justifyContent: 'center'};
/** progress 0..1 of a move that starts at frame a and lasts n frames */
export const go = (f: number, a: number, n: number, ease = Easing.out(Easing.cubic)) => interpolate(f, [a, a + n], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});
/** font size that keeps one line inside `width` */
export const fit = (t: string, width: number, max: number, k = 0.52) => Math.min(max, width / Math.max(1, t.length * k));

/** entrance used by every object: out of a blur, a little smaller, no sound */
export const In: React.FC<{at: number; y?: number; style?: React.CSSProperties; children: React.ReactNode}> = ({at: when, y = 24, style, children}) => {
	const at = when < 6 ? when - 14 : when, f = useCurrentFrame(), p = go(f, at, 8); // the first frame of the reel is never empty
	if (f < at) return null;
	return <div style={{...style, opacity: p, filter: p < 1 ? `blur(${(1 - p) * 16}px)` : undefined, transform: `translateY(${(1 - p) * y}px) scale(${0.88 + 0.12 * p})`}}>{children}</div>;
};
/** centred object at height y */
export const At: React.FC<{y: number; at: number; children: React.ReactNode}> = ({y, at, children}) => <div style={{position: 'absolute', left: 0, right: 0, top: y, ...center}}><In at={at}>{children}</In></div>;

/** words come up one after the other. Whole words, so Hebrew and English mix safely. */
export const Words: React.FC<{t: string; at: number; style?: React.CSSProperties}> = ({t, at, style}) => {
	const f = useCurrentFrame();
	return <div dir="rtl" style={{whiteSpace: 'nowrap', ...style}}>{t.split(' ').map((w, i) => {const p = go(f, at + i * 2.2, 8); return <React.Fragment key={i}>{i ? ' ' : ''}<span style={{display: 'inline-block', opacity: p, filter: p < 1 ? `blur(${(1 - p) * 9}px)` : undefined, transform: `translateX(${(p - 1) * 18}px)`}}><bdi>{w}</bdi></span></React.Fragment>;})}</div>;
};

export const Stage: React.FC = () => {
	const f = useCurrentFrame();
	return (
		<AbsoluteFill style={{background: 'var(--bg)'}}>
			<AbsoluteFill style={{background: `radial-gradient(ellipse 640px 480px at 50% ${38 + Math.sin(f / 50) * 1.5}%, ${ac(18)}, transparent 72%)`}} />
			<AbsoluteFill style={{backgroundImage: 'linear-gradient(rgba(255,255,255,.028) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.028) 1px, transparent 1px)', backgroundSize: '42px 42px'}} />
		</AbsoluteFill>
	);
};

export const Title: React.FC<{t: Data['titles'][0]}> = ({t}) => {
	const f = useCurrentFrame(), at = t.a === 0 ? -14 : t.a + 3;
	return (
		<div style={{position: 'absolute', top: 138, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
			<Words t={t.l1} at={at} style={{...sans(fit(t.l1, 920, 64), '#fff', 300), lineHeight: '82px'}} />
			<Words t={t.l2} at={at + 3} style={{...serif(fit(t.l2, 920, 96), 'var(--hot)'), lineHeight: '108px', textShadow: `0 0 34px ${ac(45)}`}} />
			<div style={{marginTop: 12, height: 5, borderRadius: 9, width: 460 * go(f, at + 5, 15), background: 'var(--ac)', boxShadow: `0 0 18px ${ac(60)}`}} />
		</div>
	);
};

export const Card: React.FC<{w: number; h: number; hot?: number; style?: React.CSSProperties; children?: React.ReactNode}> = ({w, h, hot = 0, style, children}) => (
	<div style={{width: w, height: h, boxSizing: 'border-box', borderRadius: 28, ...center, background: `radial-gradient(ellipse 90% 70% at 50% 20%, ${ac(16 + hot * 24)}, transparent 75%), color-mix(in srgb, var(--bg) 88%, #fff)`, border: `2px solid color-mix(in srgb, var(--hot) ${Math.round(hot * 80)}%, rgba(255,240,230,.16))`, boxShadow: `0 26px 50px rgba(0,0,0,.5)${hot ? `, 0 0 ${60 * hot}px ${ac(45 * hot)}` : ''}`, ...style}}>{children}</div>
);
export const Glow: React.FC<{t: string; size: number}> = ({t, size}) => <div dir="rtl" style={{...serif(size, 'var(--hot)', 700), whiteSpace: 'nowrap', textShadow: `0 0 50px ${ac(60)}`}}>{t}</div>;
export const Tick: React.FC<{at: number; s?: number}> = ({at, s = 58}) => {
	const p = go(useCurrentFrame(), at, 8);
	return <svg width={s} height={s} viewBox="0 0 24 24"><path d="M4 13l5.5 5.5L20.5 6" pathLength={1} fill="none" stroke="var(--hot)" strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" strokeDasharray="1" strokeDashoffset={1 - p} opacity={p ? 1 : 0} /></svg>;
};
/** typing: how much of the text is visible, and the blinking cursor */
export const typed = (f: number, t: string, a: number, b: number) => t.slice(0, Math.round(interpolate(f, [a, Math.max(a + 1, b)], [0, t.length], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})));
export const Caret: React.FC = () => <span style={{opacity: useCurrentFrame() % 16 < 9 ? 1 : 0, color: 'var(--ac)', fontWeight: 300}}>|</span>;
export const Send: React.FC<{press: number; s?: number}> = ({press, s = 70}) => {
	const f = useCurrentFrame();
	return <div style={{width: s, height: s, borderRadius: 20, background: 'var(--ac)', ...center, flexShrink: 0, transform: `scale(${f > press && f < press + 6 ? 0.84 : 1})`}}><svg width={s * 0.56} height={s * 0.56} viewBox="0 0 24 24"><path d="M12 20V5M5.5 11.5 12 5l6.5 6.5" fill="none" stroke="#fff" strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round" /></svg></div>;
};
