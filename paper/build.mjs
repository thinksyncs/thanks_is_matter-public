// Typeset paper/alphaxiv.tex with the pdfTeX worker from texlive@1.2.0.
// Usage from the repository root with Node.js 22 or later and the pinned npm tarball.
// node paper/build.mjs texlive-1.2.0.tgz paper/alphaxiv.tex <optional-output-directory>
// With no destination, report the checksums and keep the result in memory.
// Pass SOURCE_DATE_EPOCH to override the timestamp for this edition.
// The worker sees only its TeX tree, the source, and the previous pass's aux file.
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import {gunzipSync} from 'node:zlib';
import {createHash} from 'node:crypto';
const integrity = "hcs+WC419GgfGfW2oBFbi3LUbRBef7KK+1bqywd2iVTeAyDpGduRetHiBK5vaNNtSUFdsxXbvr3yESAv1CDGrw==";
const sha = data => createHash('sha256').update(data).digest('hex');
const tgz = fs.readFileSync(process.argv[2]);
if (createHash('sha512').update(tgz).digest('base64') !== integrity) throw Error('Unexpected TeX distribution');
const tar = gunzipSync(tgz);
const files = new Map();
for (let off = 0;off + 512 <= tar.length;) {
  const read = (start,len) => tar.toString('utf8',off+start,off+start+len).split('\0')[0];
  const name = read(0,100);
  if (!name) break;
  const prefix = read(345,155);
  const size = parseInt(read(124,12),8);
  if (!Number.isSafeInteger(size) || size<0) throw Error('Bad tar length');
  files.set(prefix ? prefix + '/' + name : name,tar.subarray(off+512,off+512+size));
  off += 512 + 512 * Math.ceil(size / 512);
}
function get(name) {
 const buf=files.get('package/'+name);
 if (!buf) throw Error('Missing file '+name);
 return buf;
}
const source = fs.readFileSync(process.argv[3] || 'paper/alphaxiv.tex');
const dest = process.argv[4];
const inputs = get('texlive.lst').toString().trim().split(/\r?\n/);
const worker = new vm.Script(get('pdftex-worker.js').toString());
const flags = ['-interaction=nonstopmode','-halt-on-error','-no-shell-escape','-output-format','pdf','alphaxiv.tex'];
process.env.TZ = 'UTC';
const instant = Number(process.env.SOURCE_DATE_EPOCH || 1798685400) * 1000;
if (!Number.isFinite(instant)) throw Error('Supply SOURCE_DATE_EPOCH in seconds.');
class FixedDate extends Date {
  constructor(...args) { super(...(args.length ? args : [instant])); }
  static now() { return instant; }
}
function compile(aux) {
  const lines = [];
  const context = vm.createContext({Date:FixedDate, self:{postMessage(raw) {
    const msg = JSON.parse(raw);
    if (msg.command==='error') lines.push('ERROR ' + msg.message);
    if (msg.contents) lines.push(msg.contents);
  }}});
  worker.runInContext(context);
  const vfs = context.g;
  const put=(dir, name, buf) => vfs.Ma(dir,name,new Uint8Array(buf),true,true);
  for (const entry of inputs) {
    if (!entry || entry==='/.') continue;
    if (entry.endsWith('/.')) vfs.oc('/',entry.slice(0,-2),true,true);
    else put(path.dirname(entry),path.basename(entry),get('texlive'+entry));
  }
  put('/','alphaxiv.tex',source);
  if (aux) put('/','alphaxiv.aux',aux);
  context.self.onmessage({data:JSON.stringify({command:'run',arguments:flags})});
  const read = ext => Buffer.from(vfs.readFile('/alphaxiv.'+ext));
  try {
    return {pdf:read('pdf'),aux:read('aux'),log:read('log')};
  } catch (e) { console.error(lines.slice(-22).join('\n'));throw e; }
}
if (dest) fs.mkdirSync(dest,{recursive:true});
const first=compile(), last=compile(first.aux);
if (dest) for (const [ext,bytes] of Object.entries(last)) fs.writeFileSync(path.join(dest,'alphaxiv.'+ext),bytes);
const warnings=last.log.toString('latin1').split('\n').filter(l=>/Warning|Overfull|Underfull|Missing character|^!/.test(l));
console.log(JSON.stringify({source_sha256:sha(source),pdf_sha256:sha(last.pdf),pdf_bytes:last.pdf.length,
  pdf_id:last.pdf.toString('latin1').match(/\/ID\s*\[<([0-9A-F]+)>/i)?.[1],aux_sha256:sha(last.aux),aux_stable:first.aux.equals(last.aux),warnings,flags},null,2));
if (!first.aux.equals(last.aux) || warnings.some(l=>!/Underfull/.test(l)))process.exitCode=1;
