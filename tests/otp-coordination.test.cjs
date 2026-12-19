const {test} = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const source = fs.readFileSync("static/accounts/otp-auto.js", "utf8");
const catalog = fs.readFileSync("locale/fa/LC_MESSAGES/djangojs.po", "utf8");
const messages = new Map([...catalog.matchAll(/^msgid (".+")\nmsgstr (".+")$/gm)].map(
  ([, id, value]) => [JSON.parse(id), JSON.parse(value)]
));
function harness(value = "", defaultValue = "") {
  const handlers = {}, submissions = [], redirects = [];
  const input = {value, defaultValue, readOnly:false, getAttribute:()=>null, setAttribute(){}, focus(){}, select(){}, addEventListener(n,f){handlers[n]=f}};
  const status = {id:"otp-status", setAttribute(){}, textContent:""};
  const retry = {hidden:true, focus(){}}, fallback={hidden:false};
  const form = {dataset:{}, elements:{code:input}, action:"/account/verify/", querySelector(s){return {"[data-otp-fallback]":fallback,"[data-otp-status]":status,"[data-otp-retry]":retry}[s]}, querySelectorAll:()=>[], setAttribute(){}, removeAttribute(){}, addEventListener(n,f){handlers[n]=f}};
  const context={gettext:message=>messages.get(message) ?? message,window:{fetch:true},document:{querySelector:s=>s==="[data-otp-auto]"?form:null},FormData:class{set(k,v){this[k]=v}},fetch:(url,opts)=>new Promise((resolve,reject)=>submissions.push({resolve,reject,code:opts.body.code})),location:{assign:x=>redirects.push(x)},DOMParser:class{parseFromString(){return {querySelectorAll:()=>[{textContent:"رمز واردشده معتبر نیست."}]}}}};
  vm.runInNewContext(source,context);
  return {input,status,retry,fallback,submissions,redirects,handlers};
}
test("exact request counts, rejected code suppression and corrected leading-zero entry", async()=>{
  const h=harness();
  h.input.value="0123"; await h.handlers.input(); assert.equal(h.submissions.length,0);
  h.input.value="01234"; const pending=h.handlers.input();
  await h.handlers.change(); await h.handlers.submit({preventDefault(){}});
  assert.equal(h.submissions.length,1);
  h.submissions[0].resolve({ok:true,headers:{get:()=> "text/html"},text:async()=>""});
  await pending; assert.match(h.status.textContent,/معتبر نیست/);
  await h.handlers.input(); assert.equal(h.submissions.length,1);
  h.input.value="۰۱۲۳۵"; const next=h.handlers.input();
  assert.equal(h.submissions[1].code,"01235");
  h.submissions[1].resolve({ok:true,headers:{get:()=> "application/json"},json:async()=>({redirect:"/account/"})});
  await next; await h.handlers.change(); assert.equal(h.submissions.length,2);
  assert.deepEqual(h.redirects,["/account/"]);
});
test("uncertain transport failure never automatically replays",async()=>{
  const h=harness(); h.input.value="٠١٢٣٤"; const pending=h.handlers.input();
  h.submissions[0].reject(new Error("network")); await pending;
  assert.equal(h.retry.hidden,false); assert.match(h.status.textContent,/ارتباط/);
  h.input.value="01235"; await h.handlers.change(); await h.handlers.submit({preventDefault(){}});
  assert.equal(h.submissions.length,1); assert.deepEqual(h.redirects,[]);
});

test("late initialization submits early input once but never replays server-rendered rejection", async()=>{
  const early=harness("۰۱۲۳۴");
  assert.equal(early.submissions.length,1);
  assert.equal(early.submissions[0].code,"01234");
  await early.handlers.change();
  assert.equal(early.submissions.length,1);
  early.submissions[0].resolve({ok:true,headers:{get:()=> "application/json"},json:async()=>({redirect:"/account/"})});
  const rejected=harness("99999","99999");
  assert.equal(rejected.submissions.length,0);
  await rejected.handlers.change();
  assert.equal(rejected.submissions.length,0);
});
