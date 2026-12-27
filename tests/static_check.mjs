// Dev-only static validation. Node.js is not required to run Creator Auto Studio.
import fs from "node:fs";
import path from "node:path";
import assert from "node:assert/strict";
import {fileURLToPath} from "node:url";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const read = name => fs.readFileSync(path.join(root,name),"utf8");
const html = read("frontend/index.html"), js = read("frontend/app.js");
const vi = JSON.parse(read("i18n/vi.json")), en = JSON.parse(read("i18n/en.json"));
assert.deepEqual(Object.keys(vi).sort(),Object.keys(en).sort());
const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map(x=>x[1]);
assert.equal(new Set(ids).size,ids.length,"duplicate HTML ID");
for(const m of html.matchAll(/\bfor="([^"]+)"/g))assert(ids.includes(m[1]),"label points at missing ID: "+m[1]);
for(const m of html.matchAll(/data-(?:i18n|placeholder)="([^"]+)"/g))assert(m[1] in vi,"missing HTML translation: "+m[1]);
for(const m of js.matchAll(/(?:\$|\btext|\bbind|\bchoices|\bhealth)\("([^"]+)"(?=[,)])/g))assert(ids.includes(m[1]),"missing UI node: "+m[1]);
for(const m of js.matchAll(/\bt\("([^"]+)"\)/g))if(!m[1].endsWith("_"))assert(m[1] in vi,"missing JS translation: "+m[1]);
for(const id of ["hoat-hinh-ke-chuyen","gioi-thieu-cong-cu"]){
  const m=JSON.parse(read("skills/"+id+"/meta.json"));
  assert.equal(m.id,id);assert.equal(m.enabled,true);assert(read("skills/"+id+"/SKILL.md").trim().length>20);
}
assert(!/\binnerHTML\b|\beval\s*\(|localStorage|sessionStorage/.test(js),"unsafe frontend storage/rendering");
assert(read("backend/config.py").includes('HOST = "127.0.0.1"'));
assert(read("backend/app.py").includes("host=HOST, port=PORT"));
assert(read("LICENSE").includes("Copyright (c) 2026 Creator Auto Studio Contributors"));
for (const heading of [1,2,3,4,5,6,7])assert(read("USER_GUIDE.md").includes("## "+heading+". "));
console.log("PASS: "+ids.length+" unique DOM IDs, "+Object.keys(vi).length+" matching translation keys, 2 skills, loopback config, license and 7 guide sections.");
