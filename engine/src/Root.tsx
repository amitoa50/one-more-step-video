import React from 'react';
import {Composition} from 'remotion';
import {Reel} from './Reel';
import type {Data} from './kit';

const empty: Data = {dur: 30, theme: {bg: '#1B1614', accent: '#D97757', hot: '#E88A63'}, face: {x: 540, hair: 300, chin: 900}, shots: [{k: 'full', a: 0, b: 30}], caps: [], big: [], titles: [], scenes: []};

/** One composition. Everything about a reel comes from the props file that scripts/reel.py writes. */
export const Root: React.FC = () => (
	<Composition id="reel" component={Reel} width={1080} height={1920} fps={30} durationInFrames={30} defaultProps={{data: empty}} calculateMetadata={({props}) => ({durationInFrames: props.data.dur})} />
);
