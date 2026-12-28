// several test frames from one bundle: node stills.mjs PROPS PUBLIC_DIR OUT_DIR 45,120,300
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';

const [props, publicDir, out, list] = process.argv.slice(2);
const inputProps = JSON.parse(fs.readFileSync(props, 'utf8')), frames = list.split(',').map(Number);
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), publicDir});
const puppeteerInstance = await openBrowser('chrome', {chromiumOptions: {gl: 'angle'}});
const opts = {serveUrl, inputProps, puppeteerInstance, timeoutInMilliseconds: 120000, logLevel: 'error'};
const composition = await selectComposition({...opts, id: 'reel'});
for (const [i, frame] of frames.entries()) await renderStill({...opts, composition, frame, scale: 0.5, imageFormat: 'png', output: path.join(out, `${String(i).padStart(2, '0')}.png`)});
await puppeteerInstance.close({silent: true});
fs.rmSync(serveUrl, {recursive: true, force: true});
process.exit(0);
