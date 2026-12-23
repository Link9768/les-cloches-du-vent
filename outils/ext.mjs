import { build } from 'esbuild';
await build({ entryPoints: ['outils/addons.src.js'], bundle: true, minify: true, format: 'esm', outfile: 'game/lib/addons.js', plugins: [{ name: 'x', setup(b) { b.onResolve({ filter: /^three$/ }, () => ({ path: 'three', external: true })); } }] });
