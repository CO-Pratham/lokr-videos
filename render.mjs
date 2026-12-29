// node render.mjs 02-beta-launch              -> <reel>/out/lokr-<reel>.mp4 (needs out/mix.wav: run that reel's audio.py first)
// node render.mjs 02-beta-launch 1 5 -1       -> stills only, out/f_<t>.png
import { createRequire } from 'module'; import { execFileSync } from 'child_process'; import { mkdirSync, rmSync, globSync } from 'fs'; import os from 'os';
const pw = globSync(os.homedir() + '/.npm/_npx/*/node_modules/playwright-core/package.json')[0];
if (!pw) throw new Error('playwright-core missing: run `npx playwright --version` once');
const { chromium } = createRequire(pw)('playwright-core');
const [reel, ...rest] = process.argv.slice(2), D = import.meta.dirname + '/' + reel, FPS = 30, stills = rest.map(Number);
mkdirSync(D + '/out', { recursive: true });
const b = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' });
const open = async () => { const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('pageerror', e => { throw e; }); await p.goto('file://' + D + '/index.html'); await p.evaluate(() => Promise.all([...document.fonts].map(f => f.load()))); return p; };
const shot = async (p, t, path) => { await p.evaluate(t => seek(t), t); await p.screenshot(path.endsWith('png') ? { path } : { path, type: 'jpeg', quality: 95 }); };
if (stills.length) { const p = await open(); for (const t of stills) await shot(p, t, `${D}/out/f_${t}.png`); await b.close(); process.exit(); }
mkdirSync(D + '/out/frames', { recursive: true });
const N = await (await open()).evaluate(() => window.DUR) * FPS, W = 5;
await Promise.all([...Array(W).keys()].map(async k => { const p = await open(); for (let i = k; i < N; i += W) await shot(p, i / FPS, `${D}/out/frames/${String(i).padStart(4, '0')}.jpg`); }));
await Promise.race([b.close(), new Promise(r => setTimeout(r, 5000))]); // Chrome sometimes hangs on close
execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', FPS, '-i', D + '/out/frames/%04d.jpg', '-i', D + '/out/mix.wav', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-crf', 17, '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', `${D}/out/lokr-${reel}.mp4`].map(String), { stdio: 'inherit' });
rmSync(D + '/out/frames', { recursive: true });
process.exit();
