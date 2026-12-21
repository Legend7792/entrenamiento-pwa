// minify.mjs — OPCIONAL, no se aplica por defecto (tu SW verifica gt-build por archivo).
// Requiere: npm i -D esbuild. Uso: node minify.mjs  (genera dist/ sin tocar los originales).
import { build } from 'esbuild';
await build({ entryPoints:['app.js'], bundle:true, minify:true, format:'esm', outfile:'dist/app.min.js', target:'es2020' });
console.log('dist/app.min.js generado. Para usarlo deberías adaptar sw.js y el index; no se aplica solo.');
