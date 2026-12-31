import"./DsnmJJEf.js";import{P as Ne,ad as Ge,b0 as Ve,A as re,R as x,w as je,B as Ce,g as h,av as fa,af as va,ag as da,ah as De,z as ne,D as V,C as pa,E as ha,Q as pe,ak as _a,b1 as _e,b2 as me,ai as ma,b3 as Pe,aG as ga,b4 as ye,J as Je,_ as ba,al as ke,am as Ke,b5 as wa,b6 as we,ap as Aa,aI as Me,b7 as Sa,x as Ea,b8 as Ca,I as ya,b9 as Ia,V as Xe,ba as Na,ae as ka,bb as Ma,U as Ra,bc as xa,T as Ta,aH as La,X as Fe,a2 as Oa,bd as $e,be as Da,bf as Pa,au as Fa,bg as $a,p as ce,ac as Ba,o as Re,b as O,c as ue,d as S,s as N,q as xe,r as b,k as Te,a as le,u as de,m as Ye,i as ie,bh as Be,j as B,bi as te,aw as Ha,e as Ua,f as U,t as H,ab as za,n as qa}from"./shxqFNk3.js";import{s as G}from"./Blqm7ik2.js";import{g as He,a as Wa,s as J,f as Ga}from"./B213QjT_.js";import{s as Va,p as Ue,b as oe}from"./BMz53y4q.js";import{p as se,r as Le,s as Qe,i as Ae,b as ja}from"./DIysBmSk.js";function Oe(s,e){return e}function Ja(s,e,a){for(var t=s.items,n=[],c=e.length,i=0;i<c;i++)Ca(e[i].e,n,!0);var u=c>0&&n.length===0&&a!==null;if(u){var d=a.parentNode;ya(d),d.append(a),t.clear(),$(s,e[0].prev,e[c-1].next)}Ia(n,()=>{for(var f=0;f<c;f++){var _=e[f];u||(t.delete(_.k),$(s,_.prev,_.next)),Me(_.e,!u)}})}function he(s,e,a,t,n,c=null){var i=s,u={flags:e,items:new Map,first:null},d=(e&Ve)!==0;if(d){var f=s;i=x?re(je(f)):f.appendChild(Ne())}x&&Ce();var _=null,E=!1,w=new Map,I=fa(()=>{var A=a();return ba(A)?A:A==null?[]:Je(A)}),o,m;function v(){Ka(m,o,u,w,i,n,e,t,a),c!==null&&(o.length===0?_?ke(_):_=pe(()=>c(i)):_!==null&&Ke(_,()=>{_=null}))}Ge(()=>{m??=Xe,o=h(I);var A=o.length;if(E&&A===0)return;E=A===0;let C=!1;if(x){var T=va(i)===da;T!==(A===0)&&(i=De(),re(i),ne(!1),C=!0)}if(x){for(var P=null,y,r=0;r<A;r++){if(V.nodeType===pa&&V.data===ha){i=V,C=!0,ne(!1);break}var l=o[r],p=t(l,r);y=Ie(V,u,P,null,l,p,r,n,e,a),u.items.set(p,y),P=y}A>0&&re(De())}if(x)A===0&&c&&(_=pe(()=>c(i)));else if(_a()){var k=new Set,F=ma;for(r=0;r<A;r+=1){l=o[r],p=t(l,r);var M=u.items.get(p)??w.get(p);M?(e&(_e|me))!==0&&Ze(M,l,r,e):(y=Ie(null,u,null,null,l,p,r,n,e,a,!0),w.set(p,y)),k.add(p)}for(const[g,L]of u.items)k.has(g)||F.skipped_effects.add(L.e);F.add_callback(v)}else v();C&&ne(!0),h(I)}),x&&(i=V)}function Ka(s,e,a,t,n,c,i,u,d){var f=(i&Sa)!==0,_=(i&(_e|me))!==0,E=e.length,w=a.items,I=a.first,o=I,m,v=null,A,C=[],T=[],P,y,r,l;if(f)for(l=0;l<E;l+=1)P=e[l],y=u(P,l),r=w.get(y),r!==void 0&&(r.a?.measure(),(A??=new Set).add(r));for(l=0;l<E;l+=1){if(P=e[l],y=u(P,l),r=w.get(y),r===void 0){var p=t.get(y);if(p!==void 0){t.delete(y),w.set(y,p);var k=v?v.next:o;$(a,v,p),$(a,p,k),Se(p,k,n),v=p}else{var F=o?o.e.nodes_start:n;v=Ie(F,a,v,v===null?a.first:v.next,P,y,l,c,i,d)}w.set(y,v),C=[],T=[],o=v.next;continue}if(_&&Ze(r,P,l,i),(r.e.f&we)!==0&&(ke(r.e),f&&(r.a?.unfix(),(A??=new Set).delete(r))),r!==o){if(m!==void 0&&m.has(r)){if(C.length<T.length){var M=T[0],g;v=M.prev;var L=C[0],z=C[C.length-1];for(g=0;g<C.length;g+=1)Se(C[g],M,n);for(g=0;g<T.length;g+=1)m.delete(T[g]);$(a,L.prev,z.next),$(a,v,L),$(a,z,M),o=M,v=z,l-=1,C=[],T=[]}else m.delete(r),Se(r,o,n),$(a,r.prev,r.next),$(a,r,v===null?a.first:v.next),$(a,v,r),v=r;continue}for(C=[],T=[];o!==null&&o.k!==y;)(o.e.f&we)===0&&(m??=new Set).add(o),T.push(o),o=o.next;if(o===null)continue;r=o}C.push(r),v=r,o=r.next}if(o!==null||m!==void 0){for(var D=m===void 0?[]:Je(m);o!==null;)(o.e.f&we)===0&&D.push(o),o=o.next;var R=D.length;if(R>0){var q=(i&Ve)!==0&&E===0?n:null;if(f){for(l=0;l<R;l+=1)D[l].a?.measure();for(l=0;l<R;l+=1)D[l].a?.fix()}Ja(a,D,q)}}f&&Aa(()=>{if(A!==void 0)for(r of A)r.a?.apply()}),s.first=a.first&&a.first.e,s.last=v&&v.e;for(var j of t.values())Me(j.e);t.clear()}function Ze(s,e,a,t){(t&_e)!==0&&Pe(s.v,e),(t&me)!==0?Pe(s.i,a):s.i=a}function Ie(s,e,a,t,n,c,i,u,d,f,_){var E=(d&_e)!==0,w=(d&wa)===0,I=E?w?ga(n,!1,!1):ye(n):n,o=(d&me)===0?i:ye(i),m={i:o,v:I,k:c,a:null,e:null,prev:a,next:t};try{if(s===null){var v=document.createDocumentFragment();v.append(s=Ne())}return m.e=pe(()=>u(s,I,o,f),x),m.e.prev=a&&a.e,m.e.next=t&&t.e,a===null?_||(e.first=m):(a.next=m,a.e.next=m.e),t!==null&&(t.prev=m,t.e.prev=m.e),m}finally{}}function Se(s,e,a){for(var t=s.next?s.next.e.nodes_start:a,n=e?e.e.nodes_start:a,c=s.e.nodes_start;c!==null&&c!==t;){var i=Ea(c);n.before(c),c=i}}function $(s,e,a){e===null?s.first=a:(e.next=a,e.e.next=a&&a.e),a!==null&&(a.prev=e,a.e.prev=e&&e.e)}function Xa(s,e,a,t,n,c){let i=x;x&&Ce();var u,d,f=null;x&&V.nodeType===Na&&(f=V,Ce());var _=x?V:s,E;Ge(()=>{const w=e()||null;var I=Ma;w!==u&&(E&&(w===null?Ke(E,()=>{E=null,d=null}):w===d?ke(E):Me(E)),w&&w!==d&&(E=pe(()=>{if(f=x?f:document.createElementNS(I,w),Ra(f,f),t){x&&xa(w)&&f.append(document.createComment(""));var o=x?je(f):f.appendChild(Ne());x&&(o===null?ne(!1):re(o)),t(f,o)}Xe.nodes_end=f,_.before(f)})),u=w,u&&(d=u))},ka),i&&(ne(!0),re(_))}function Ya(s=!1){const e=Ta,a=e.l.u;if(!a)return;let t=()=>Pa(e.s);if(s){let n=0,c={};const i=Fa(()=>{let u=!1;const d=e.s;for(const f in d)d[f]!==c[f]&&(c[f]=d[f],u=!0);return u&&n++,n});t=()=>h(i)}a.b.length&&La(()=>{ze(e,t),$e(a.b)}),Fe(()=>{const n=Oa(()=>a.m.map(Da));return()=>{for(const c of n)typeof c=="function"&&c()}}),a.a.length&&Fe(()=>{ze(e,t),$e(a.a)})}function ze(s,e){if(s.l.s)for(const a of s.l.s)h(a);e()}const Qa={get status(){return Ue.status},get url(){return Ue.url}};Va.updated.check;const Za=Qa;$a();/**
 * @license @lucide/svelte v0.544.0 - ISC
 *
 * ISC License
 * 
 * Copyright (c) for portions of Lucide are held by Cole Bemis 2013-2023 as part of Feather (MIT). All other copyright (c) for Lucide are held by Lucide Contributors 2025.
 * 
 * Permission to use, copy, modify, and/or distribute this software for any
 * purpose with or without fee is hereby granted, provided that the above
 * copyright notice and this permission notice appear in all copies.
 * 
 * THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
 * WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
 * MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
 * ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
 * WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
 * ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
 * OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
 * 
 * ---
 * 
 * The MIT License (MIT) (for portions derived from Feather)
 * 
 * Copyright (c) 2013-2023 Cole Bemis
 * 
 * Permission is hereby granted, free of charge, to any person obtaining a copy
 * of this software and associated documentation files (the "Software"), to deal
 * in the Software without restriction, including without limitation the rights
 * to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 * copies of the Software, and to permit persons to whom the Software is
 * furnished to do so, subject to the following conditions:
 * 
 * The above copyright notice and this permission notice shall be included in all
 * copies or substantial portions of the Software.
 * 
 * THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 * IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 * AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 * LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 * OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
 * SOFTWARE.
 * 
 */const et={xmlns:"http://www.w3.org/2000/svg",width:24,height:24,viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":2,"stroke-linecap":"round","stroke-linejoin":"round"};var at=Ba("<svg><!><!></svg>");function ea(s,e){ce(e,!0);const a=se(e,"color",3,"currentColor"),t=se(e,"size",3,24),n=se(e,"strokeWidth",3,2),c=se(e,"absoluteStrokeWidth",3,!1),i=se(e,"iconNode",19,()=>[]),u=Le(e,["$$slots","$$events","$$legacy","name","color","size","strokeWidth","absoluteStrokeWidth","iconNode","children"]);var d=at();He(d,E=>({...et,...u,width:t(),height:t(),stroke:a(),"stroke-width":E,class:["lucide-icon lucide",e.name&&`lucide-${e.name}`,e.class]}),[()=>c()?Number(n())*24/Number(t()):n()]);var f=S(d);he(f,17,i,Oe,(E,w)=>{var I=de(()=>Ye(h(w),2));let o=()=>h(I)[0],m=()=>h(I)[1];var v=Te(),A=le(v);Xa(A,o,!0,(C,T)=>{He(C,()=>({...m()}))}),O(E,v)});var _=N(f);Re(_,()=>e.children??xe),b(d),O(s,d),ue()}function tt(s,e){ce(e,!0);/**
 * @license @lucide/svelte v0.544.0 - ISC
 *
 * ISC License
 *
 * Copyright (c) for portions of Lucide are held by Cole Bemis 2013-2023 as part of Feather (MIT). All other copyright (c) for Lucide are held by Lucide Contributors 2025.
 *
 * Permission to use, copy, modify, and/or distribute this software for any
 * purpose with or without fee is hereby granted, provided that the above
 * copyright notice and this permission notice appear in all copies.
 *
 * THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
 * WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
 * MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
 * ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
 * WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
 * ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
 * OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
 *
 * ---
 *
 * The MIT License (MIT) (for portions derived from Feather)
 *
 * Copyright (c) 2013-2023 Cole Bemis
 *
 * Permission is hereby granted, free of charge, to any person obtaining a copy
 * of this software and associated documentation files (the "Software"), to deal
 * in the Software without restriction, including without limitation the rights
 * to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 * copies of the Software, and to permit persons to whom the Software is
 * furnished to do so, subject to the following conditions:
 *
 * The above copyright notice and this permission notice shall be included in all
 * copies or substantial portions of the Software.
 *
 * THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 * IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 * AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 * LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 * OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
 * SOFTWARE.
 *
 */let a=Le(e,["$$slots","$$events","$$legacy"]);const t=[["path",{d:"M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"}],["path",{d:"M9 18c-4.51 2-5-2-7-2"}]];ea(s,Qe({name:"github"},()=>a,{get iconNode(){return t},children:(n,c)=>{var i=Te(),u=le(i);Re(u,()=>e.children??xe),O(n,i)},$$slots:{default:!0}})),ue()}const st=""+new URL("../assets/logo.uFTCCvIk.svg",import.meta.url).href;function qe(s,e){ce(e,!0);/**
 * @license @lucide/svelte v0.544.0 - ISC
 *
 * ISC License
 *
 * Copyright (c) for portions of Lucide are held by Cole Bemis 2013-2023 as part of Feather (MIT). All other copyright (c) for Lucide are held by Lucide Contributors 2025.
 *
 * Permission to use, copy, modify, and/or distribute this software for any
 * purpose with or without fee is hereby granted, provided that the above
 * copyright notice and this permission notice appear in all copies.
 *
 * THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
 * WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
 * MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
 * ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
 * WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
 * ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
 * OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
 *
 * ---
 *
 * The MIT License (MIT) (for portions derived from Feather)
 *
 * Copyright (c) 2013-2023 Cole Bemis
 *
 * Permission is hereby granted, free of charge, to any person obtaining a copy
 * of this software and associated documentation files (the "Software"), to deal
 * in the Software without restriction, including without limitation the rights
 * to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 * copies of the Software, and to permit persons to whom the Software is
 * furnished to do so, subject to the following conditions:
 *
 * The above copyright notice and this permission notice shall be included in all
 * copies or substantial portions of the Software.
 *
 * THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 * IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 * AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 * LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 * OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
 * SOFTWARE.
 *
 */let a=Le(e,["$$slots","$$events","$$legacy"]);const t=[["path",{d:"M18 6 6 18"}],["path",{d:"m6 6 12 12"}]];ea(s,Qe({name:"x"},()=>a,{get iconNode(){return t},children:(n,c)=>{var i=Te(),u=le(i);Re(u,()=>e.children??xe),O(n,i)},$$slots:{default:!0}})),ue()}const rt="https://raw.githubusercontent.com/denk1k/hedgesage/refs/heads/main";async function aa(s,e){const a=await fetch(`${rt}/${s}`,{signal:e});if(!a.ok)throw new Error(`Could not load ${s} (HTTP ${a.status}).`);return a}const nt=async s=>(await aa(s)).json(),ta=async(s,e)=>(await aa(s,e)).text();let Ee;function xt(){return Ee??=nt("top_funds.json").catch(s=>{throw Ee=void 0,s}),Ee}function sa(s){const[e,...a]=s.trim().split(/\r?\n/).map(t=>[...t.matchAll(/(?:^|,)(?:"((?:[^"]|"")*)"|([^,]*))/g)].map(n=>n[1]?.replaceAll('""','"')??n[2]));return a.map(t=>Object.fromEntries(e.map((n,c)=>[n.trim(),t[c]??""])))}const it=s=>sa(s).map(({date:e,...a})=>({date:new Date(e.slice(0,10)),...Object.fromEntries(Object.entries(a).map(([t,n])=>[t,n===""?null:+n]))})),Tt=async(s,e)=>it(await ta(`sec/backtests/${s}_backtest_values.csv`,e)),ot=async s=>sa(await ta(`sec/allocations/${s}.csv`)).map(e=>({ticker:e.ticker,nameOfIssuer:e.nameOfIssuer,value:+e.value,shares:+e.shares,allocation_percent:+e.allocation_percent})),lt=(s,e={dateStyle:"medium"})=>new Date(s).toLocaleDateString("en-US",{...e,timeZone:"UTC"}),Lt=s=>new Intl.NumberFormat("en-US",{style:"currency",currency:"USD",notation:"compact",maximumFractionDigits:2}).format(s),ct=(s,e=1,a="negative")=>new Intl.NumberFormat("en-US",{style:"percent",minimumFractionDigits:e,maximumFractionDigits:e,signDisplay:a}).format(s).replace("-","−"),Ot=s=>(+s.toFixed(2)||0).toFixed(2).replace("-","−"),Dt=s=>s.startsWith("−"),We=new Map("AB AG AM AP AQR ARS AS BAMCO BB BNY CIBC CREF DE DIFC DS FIAM FIL GP HK HMI IFP II III IMC ING JAG JANA JB LGIM LIM LLLP LP LPL MAI MAK MO NA NISA NV NWAM NWI ORIX PAR PEAK6 PKO PNO SA SBI SCGE SEI SFE SSGA STRS TCI TIAA UBS UFJ UK US al Bros Co Corp et ETFs GmbH Inc Ltd Lynn plc Pte Pty Sarl AllianceBernstein AltaRock AssetMark BlackRock BofA ClariVest ClearBridge JPMorgan MetLife NatWest NetEase NewEdge PanAgora ProFund RhumbLine SignatureFD StepStone ValueAct WindAcre".split(" ").map(s=>[s.toUpperCase(),s])),ut=new Set("AM AND AS DE FOR IN OF ON THE VOOR".split(" ")),ft=s=>s.replace(/ \.(?=\W|$)| (?=,)|\/$/g,"").replace(/[A-Z0-9']+/g,(e,a,t)=>/[\w,] $/.test(t.slice(0,a))&&/^ \w/.test(t.slice(a+e.length))&&ut.has(e)?e.toLowerCase():We.has(e)?We.get(e):e.length===1||!/[AEIOUY]/.test(e)?e:e.replace(/^(MC)?(.)(.*)$/,(c,i,u,d)=>(i?"Mc":"")+u+d.toLowerCase()));class vt extends Map{#e=new Map;#a=ie(0);#t=ie(0);#n=Be||-1;constructor(e){if(super(),e){for(var[a,t]of e)super.set(a,t);this.#t.v=super.size}}#s(e){return Be===this.#n?ie(e):ye(e)}has(e){var a=this.#e,t=a.get(e);if(t===void 0){var n=super.get(e);if(n!==void 0)t=this.#s(0),a.set(e,t);else return h(this.#a),!1}return h(t),!0}forEach(e,a){this.#r(),super.forEach(e,a)}get(e){var a=this.#e,t=a.get(e);if(t===void 0){var n=super.get(e);if(n!==void 0)t=this.#s(0),a.set(e,t);else{h(this.#a);return}}return h(t),super.get(e)}set(e,a){var t=this.#e,n=t.get(e),c=super.get(e),i=super.set(e,a),u=this.#a;if(n===void 0)n=this.#s(0),t.set(e,n),B(this.#t,super.size),te(u);else if(c!==a){te(n);var d=u.reactions===null?null:new Set(u.reactions),f=d===null||!n.reactions?.every(_=>d.has(_));f&&te(u)}return i}delete(e){var a=this.#e,t=a.get(e),n=super.delete(e);return t!==void 0&&(a.delete(e),B(this.#t,super.size),B(t,-1),te(this.#a)),n}clear(){if(super.size!==0){super.clear();var e=this.#e;B(this.#t,0);for(var a of e.values())B(a,-1);te(this.#a),e.clear()}}#r(){h(this.#a);var e=this.#e;if(this.#t.v!==e.size){for(var a of super.keys())if(!e.has(a)){var t=this.#s(0);e.set(a,t)}}for([,t]of this.#e)h(t)}keys(){return h(this.#a),super.keys()}values(){return this.#r(),super.values()}entries(){return this.#r(),super.entries()}[Symbol.iterator](){return this.entries()}get size(){return h(this.#t),super.size}}const K=new vt,dt=(s,e,a)=>K.has(s)?K.delete(s):K.set(s,{...e,reported:a}),ve=Ha({by:"sharpe_ratio_copy_scaled"});var pt=U('<span class="count svelte-qab2ug"> </span>'),ht=U("<option> </option>"),_t=U('<p class="muted svelte-qab2ug"> </p>'),mt=(s,e,a)=>dt(e(),a()),gt=U('<li class="svelte-qab2ug"><div><a> </a> <!></div> <span class="number"> </span> <button class="button icon bare edge svelte-qab2ug" type="button"><!></button></li>'),bt=U('<div class="weighting svelte-qab2ug"><label for="weighting">Weight by</label> <select id="weighting" class="field"></select></div> <ul class="svelte-qab2ug"></ul> <div class="foot svelte-qab2ug"><p class="muted svelte-qab2ug">The file lists every stock these funds last reported, with its share of the portfolio.</p> <button class="button primary" type="button"> </button> <p class="loss svelte-qab2ug" role="status"> </p></div>',1),wt=U('<p class="none svelte-qab2ug">No funds yet. Add them with the + in the <a>list of funds</a>.</p>'),At=U('<button type="button">Create a portfolio<!></button>  <dialog aria-labelledby="portfolio-title" class="svelte-qab2ug"><div class="panel svelte-qab2ug"><div class="head svelte-qab2ug"><h2 id="portfolio-title">Create a portfolio</h2> <button class="button icon bare edge" type="button" aria-label="Close"><!></button></div> <!></div></dialog>',1);function St(s,e){ce(e,!0);const a={even:"Distribute Evenly",sharpe_ratio_fund:"Sharpe Ratio (Original)",calmar_ratio_fund:"Calmar Ratio (Original)",total_return_fund:"Total Return (Original)",sharpe_ratio_copy:"Sharpe Ratio (Copied)",calmar_ratio_copy:"Calmar Ratio (Copied)",total_return_copy:"Total Return (Copied)",sharpe_ratio_copy_scaled:"Sharpe Ratio (Copied Scaled)",calmar_ratio_copy_scaled:"Calmar Ratio (Copied Scaled)",total_return_copy_scaled:"Total Return (Copied Scaled)"};let t,n=ie(!1),c=ie("");const i=de(()=>[...K].map(([r,l])=>({cik:r,fund:l,name:ft(l.name)}))),u=de(()=>{const r=h(i).map(({fund:p})=>ve.by==="even"?1:Math.max(0,p.backtest_results?.[ve.by]??0)),l=r.reduce((p,k)=>p+k,0);return r.map(p=>l?p/l:1/r.length)});async function d(){B(c,""),B(n,!0);const r=await Promise.all(h(i).map(({cik:g})=>ot(g).catch(()=>[])));B(n,!1);const l=r.map(g=>g.filter(({ticker:L})=>L&&L!=="N/A")),p=h(i).filter((g,L)=>!l[L].length).map(({name:g})=>g);if(p.length){B(c,`Found nothing to buy in the latest report of ${p.join(" and ")}. Remove ${p.length>1?"them":"it"} or try again.`);return}const k=new Map;l.forEach((g,L)=>{const z=g.reduce((D,{allocation_percent:R})=>D+R,0);for(const{ticker:D,allocation_percent:R}of g)k.set(D,(k.get(D)??0)+R/z*h(u)[L])});const F=["Ticker,Percentage Allocation",...[...k].map(g=>g.join(","))].join(`
`),M=document.createElement("a");M.href=URL.createObjectURL(new Blob([F],{type:"text/csv;charset=utf-8;"})),M.download="portfolio_allocations.csv",M.click(),URL.revokeObjectURL(M.href)}var f=At(),_=le(f);let E;_.__click=()=>t.showModal();var w=N(S(_));{var I=r=>{var l=pt(),p=S(l,!0);b(l),H(()=>G(p,K.size)),O(r,l)};Ae(w,r=>{K.size&&r(I)})}b(_);var o=N(_,2);o.__click=r=>r.target===t&&t.close();var m=S(o),v=S(m),A=N(S(v),2);A.__click=()=>t.close();var C=S(A);qe(C,{size:20}),b(A),b(v);var T=N(v,2);{var P=r=>{var l=bt(),p=le(l),k=N(S(p),2);he(k,21,()=>Object.entries(a),Oe,(R,q)=>{var j=de(()=>Ye(h(q),2));let Y=()=>h(j)[0],Q=()=>h(j)[1];var W=ht(),Z=S(W,!0);b(W);var X={};H(()=>{G(Z,Q()),X!==(X=Y())&&(W.value=(W.__value=Y())??"")}),O(R,W)}),b(k),b(p);var F=N(p,2);he(F,23,()=>h(i),({cik:R,fund:q,name:j})=>R,(R,q,j)=>{let Y=()=>h(q).cik,Q=()=>h(q).fund,W=()=>h(q).name;var Z=gt(),X=S(Z),ee=S(X);ee.__click=()=>t.close();var ra=S(ee,!0);b(ee);var na=N(ee,2);{var ia=ae=>{var be=_t(),ca=S(be);b(be),H(ua=>G(ca,`Holdings of ${ua??""}`),[()=>lt(Q().reported)]),O(ae,be)};Ae(na,ae=>{Q().reported&&ae(ia)})}b(X);var ge=N(X,2),oa=S(ge,!0);b(ge);var fe=N(ge,2);fe.__click=[mt,Y,Q];var la=S(fe);qe(la,{size:16}),b(fe),b(Z),H(ae=>{J(ee,"href",`${oe??""}/funds/${Y()??""}`),G(ra,W()),G(oa,ae),J(fe,"aria-label",`Remove ${W()??""}`)},[()=>ct(h(u)[h(j)])]),O(R,Z)}),b(F);var M=N(F,2),g=N(S(M),2);g.__click=d;var L=S(g,!0);b(g);var z=N(g,2),D=S(z,!0);b(z),b(M),H(()=>{g.disabled=h(n),G(L,h(n)?"Loading…":"Download CSV"),G(D,h(c))}),Ga(k,()=>ve.by,R=>ve.by=R),O(r,l)},y=r=>{var l=wt(),p=N(S(l));p.__click=()=>t.close(),qa(),b(l),H(()=>J(p,"href",`${oe??""}/`)),O(r,l)};Ae(T,r=>{h(i).length?r(P):r(y,!1)})}b(m),b(o),ja(o,r=>t=r,()=>t),H(r=>E=Wa(_,1,"button",null,E,r),[()=>({primary:K.size})]),za("close",o,()=>B(c,"")),O(s,f),ue()}Ua(["click"]);var Et=U('<a class="svelte-tywnaw"> </a>'),Ct=U('<header class="svelte-tywnaw"><div class="container svelte-tywnaw"><a class="logo svelte-tywnaw" aria-label="HedgeSage"><svg viewBox="10 32 759 206" aria-hidden="true" class="svelte-tywnaw"><use></use></svg></a> <nav aria-label="Main" class="svelte-tywnaw"></nav> <!> <a class="button icon bare edge" href="https://github.com/denk1k/hedgesage" aria-label="Source code on GitHub"><!></a></div></header>');function Pt(s,e){ce(e,!1);const a=[{path:"/",label:"Funds"},{path:"/walk-forward",label:"Walk-forward test"}];Ya();var t=Ct(),n=S(t),c=S(n),i=S(c),u=S(i);b(i),b(c);var d=N(c,2);he(d,5,()=>a,Oe,(w,I)=>{let o=()=>h(I).path,m=()=>h(I).label;var v=Et(),A=S(v,!0);b(v),H(()=>{J(v,"href",`${oe??""}${o()??""}`),J(v,"aria-current",Za.url.pathname===oe+o()?"page":void 0),G(A,m())}),O(w,v)}),b(d);var f=N(d,2);St(f,{});var _=N(f,2),E=S(_);tt(E,{size:20}),b(_),b(n),b(t),H(()=>{J(c,"href",`${oe??""}/`),J(u,"href",`${st}#logo`)}),O(s,t),ue()}export{Pt as H,ea as I,qe as X,nt as a,Tt as b,lt as c,K as d,he as e,ft as f,Dt as g,ct as h,Oe as i,Lt as j,it as k,xt as l,ta as m,Ot as n,ot as o,Za as p,dt as t};
