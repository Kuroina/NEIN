import {readFileSync, writeFileSync} from 'node:fs';
import {slabOf} from './upstream/iso-kit.mjs';

const [input, output] = process.argv.slice(2);
const {width, depth, height} = JSON.parse(readFileSync(input, 'utf8'));
if (![width,depth,height].every(x => Number.isFinite(x) && x >= 1 && x <= 10000))
  throw Error('Use positive dimensions from 1 to 10000 in matching units.');
const scale = 440 / Math.max((width+depth)*0.71, (width+depth)*0.36+height);
const model = slabOf({x:-width/2,y:-depth/2,w:width,d:depth,r:0},0,height,
  {origin:[320,260+height*scale*0.433], scale, azimuth:45, elevation:30});
const path = (d,color) => '<path d="'+d+'" fill="'+color+'"/>';
const svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 520"><title>Block '+[width,depth,height].join(' x ')+'</title>'
  +path(model.fill,'#306582') +model.shades.map((s,i)=>path(s,['#47859c','#38718f','#285b77','#20445e'][i])).join('')
  +path(model.top,'#91dbca')+'<path fill="none" stroke="#143a51" stroke-width="2" d="'+model.outline+model.crease+'"/></svg>';
if (/NaN|undefined|Infinity/.test(svg)) throw Error('Invalid projection');
writeFileSync(output,svg,{flag:'wx'});
