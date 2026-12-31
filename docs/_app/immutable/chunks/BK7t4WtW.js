import"./DsnmJJEf.js";import{P as ke,ad as je,b0 as Je,A as re,R,w as Ke,B as ye,g as h,av as da,af as pa,ag as ha,ah as Fe,z as ne,D as V,C as _a,E as ma,Q as pe,ak as ga,b1 as _e,b2 as me,ai as ba,b3 as $e,aG as wa,b4 as Ie,J as Xe,_ as Sa,al as Me,am as Ye,b5 as Aa,b6 as we,ap as Ea,aI as xe,b7 as Ca,x as ya,b8 as Ia,I as Na,b9 as ka,V as Qe,ba as Ma,ae as xa,bb as Ra,U as Ta,bc as La,T as Oa,aH as Pa,X as Be,a2 as Da,bd as He,be as Fa,bf as $a,au as Ba,bg as Ha,p as ue,ac as Ua,o as Re,b as O,c as ce,d as A,s as N,q as Te,r as b,k as Le,a as le,u as de,m as Ze,i as oe,bh as Ue,j as B,bi as te,aw as za,e as qa,f as U,t as H,ab as Wa,n as Ga}from"./shxqFNk3.js";import{s as G}from"./Blqm7ik2.js";import{g as ze,a as Va,s as J,f as ja}from"./B213QjT_.js";import{s as Ja,p as qe,b as ie}from"./CA6X6j-a.js";import{p as se,r as Oe,s as ea,i as Se,b as Ka}from"./DIysBmSk.js";function Pe(s,e){return e}function Xa(s,e,a){for(var t=s.items,r=[],i=e.length,o=0;o<i;o++)Ia(e[o].e,r,!0);var c=i>0&&r.length===0&&a!==null;if(c){var d=a.parentNode;Na(d),d.append(a),t.clear(),$(s,e[0].prev,e[i-1].next)}ka(r,()=>{for(var f=0;f<i;f++){var _=e[f];c||(t.delete(_.k),$(s,_.prev,_.next)),xe(_.e,!c)}})}function he(s,e,a,t,r,i=null){var o=s,c={flags:e,items:new Map,first:null},d=(e&Je)!==0;if(d){var f=s;o=R?re(Ke(f)):f.appendChild(ke())}R&&ye();var _=null,E=!1,w=new Map,I=da(()=>{var S=a();return Sa(S)?S:S==null?[]:Xe(S)}),l,m;function v(){Ya(m,l,c,w,o,r,e,t,a),i!==null&&(l.length===0?_?Me(_):_=pe(()=>i(o)):_!==null&&Ye(_,()=>{_=null}))}je(()=>{m??=Qe,l=h(I);var S=l.length;if(E&&S===0)return;E=S===0;let C=!1;if(R){var T=pa(o)===ha;T!==(S===0)&&(o=Fe(),re(o),ne(!1),C=!0)}if(R){for(var D=null,y,n=0;n<S;n++){if(V.nodeType===_a&&V.data===ma){o=V,C=!0,ne(!1);break}var u=l[n],p=t(u,n);y=Ne(V,c,D,null,u,p,n,r,e,a),c.items.set(p,y),D=y}S>0&&re(Fe())}if(R)S===0&&i&&(_=pe(()=>i(o)));else if(ga()){var k=new Set,F=ba;for(n=0;n<S;n+=1){u=l[n],p=t(u,n);var M=c.items.get(p)??w.get(p);M?(e&(_e|me))!==0&&aa(M,u,n,e):(y=Ne(null,c,null,null,u,p,n,r,e,a,!0),w.set(p,y)),k.add(p)}for(const[g,L]of c.items)k.has(g)||F.skipped_effects.add(L.e);F.add_callback(v)}else v();C&&ne(!0),h(I)}),R&&(o=V)}function Ya(s,e,a,t,r,i,o,c,d){var f=(o&Ca)!==0,_=(o&(_e|me))!==0,E=e.length,w=a.items,I=a.first,l=I,m,v=null,S,C=[],T=[],D,y,n,u;if(f)for(u=0;u<E;u+=1)D=e[u],y=c(D,u),n=w.get(y),n!==void 0&&(n.a?.measure(),(S??=new Set).add(n));for(u=0;u<E;u+=1){if(D=e[u],y=c(D,u),n=w.get(y),n===void 0){var p=t.get(y);if(p!==void 0){t.delete(y),w.set(y,p);var k=v?v.next:l;$(a,v,p),$(a,p,k),Ae(p,k,r),v=p}else{var F=l?l.e.nodes_start:r;v=Ne(F,a,v,v===null?a.first:v.next,D,y,u,i,o,d)}w.set(y,v),C=[],T=[],l=v.next;continue}if(_&&aa(n,D,u,o),(n.e.f&we)!==0&&(Me(n.e),f&&(n.a?.unfix(),(S??=new Set).delete(n))),n!==l){if(m!==void 0&&m.has(n)){if(C.length<T.length){var M=T[0],g;v=M.prev;var L=C[0],z=C[C.length-1];for(g=0;g<C.length;g+=1)Ae(C[g],M,r);for(g=0;g<T.length;g+=1)m.delete(T[g]);$(a,L.prev,z.next),$(a,v,L),$(a,z,M),l=M,v=z,u-=1,C=[],T=[]}else m.delete(n),Ae(n,l,r),$(a,n.prev,n.next),$(a,n,v===null?a.first:v.next),$(a,v,n),v=n;continue}for(C=[],T=[];l!==null&&l.k!==y;)(l.e.f&we)===0&&(m??=new Set).add(l),T.push(l),l=l.next;if(l===null)continue;n=l}C.push(n),v=n,l=n.next}if(l!==null||m!==void 0){for(var P=m===void 0?[]:Xe(m);l!==null;)(l.e.f&we)===0&&P.push(l),l=l.next;var x=P.length;if(x>0){var q=(o&Je)!==0&&E===0?r:null;if(f){for(u=0;u<x;u+=1)P[u].a?.measure();for(u=0;u<x;u+=1)P[u].a?.fix()}Xa(a,P,q)}}f&&Ea(()=>{if(S!==void 0)for(n of S)n.a?.apply()}),s.first=a.first&&a.first.e,s.last=v&&v.e;for(var j of t.values())xe(j.e);t.clear()}function aa(s,e,a,t){(t&_e)!==0&&$e(s.v,e),(t&me)!==0?$e(s.i,a):s.i=a}function Ne(s,e,a,t,r,i,o,c,d,f,_){var E=(d&_e)!==0,w=(d&Aa)===0,I=E?w?wa(r,!1,!1):Ie(r):r,l=(d&me)===0?o:Ie(o),m={i:l,v:I,k:i,a:null,e:null,prev:a,next:t};try{if(s===null){var v=document.createDocumentFragment();v.append(s=ke())}return m.e=pe(()=>c(s,I,l,f),R),m.e.prev=a&&a.e,m.e.next=t&&t.e,a===null?_||(e.first=m):(a.next=m,a.e.next=m.e),t!==null&&(t.prev=m,t.e.prev=m.e),m}finally{}}function Ae(s,e,a){for(var t=s.next?s.next.e.nodes_start:a,r=e?e.e.nodes_start:a,i=s.e.nodes_start;i!==null&&i!==t;){var o=ya(i);r.before(i),i=o}}function $(s,e,a){e===null?s.first=a:(e.next=a,e.e.next=a&&a.e),a!==null&&(a.prev=e,a.e.prev=e&&e.e)}function Qa(s,e,a,t,r,i){let o=R;R&&ye();var c,d,f=null;R&&V.nodeType===Ma&&(f=V,ye());var _=R?V:s,E;je(()=>{const w=e()||null;var I=Ra;w!==c&&(E&&(w===null?Ye(E,()=>{E=null,d=null}):w===d?Me(E):xe(E)),w&&w!==d&&(E=pe(()=>{if(f=R?f:document.createElementNS(I,w),Ta(f,f),t){R&&La(w)&&f.append(document.createComment(""));var l=R?Ke(f):f.appendChild(ke());R&&(l===null?ne(!1):re(l)),t(f,l)}Qe.nodes_end=f,_.before(f)})),c=w,c&&(d=c))},xa),o&&(ne(!0),re(_))}function Za(s=!1){const e=Oa,a=e.l.u;if(!a)return;let t=()=>$a(e.s);if(s){let r=0,i={};const o=Ba(()=>{let c=!1;const d=e.s;for(const f in d)d[f]!==i[f]&&(i[f]=d[f],c=!0);return c&&r++,r});t=()=>h(o)}a.b.length&&Pa(()=>{We(e,t),He(a.b)}),Be(()=>{const r=Da(()=>a.m.map(Fa));return()=>{for(const i of r)typeof i=="function"&&i()}}),a.a.length&&Be(()=>{We(e,t),He(a.a)})}function We(s,e){if(s.l.s)for(const a of s.l.s)h(a);e()}const et={get status(){return qe.status},get url(){return qe.url}};Ja.updated.check;const at=et;Ha();/**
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
 */const tt={xmlns:"http://www.w3.org/2000/svg",width:24,height:24,viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":2,"stroke-linecap":"round","stroke-linejoin":"round"};var st=Ua("<svg><!><!></svg>");function ta(s,e){ue(e,!0);const a=se(e,"color",3,"currentColor"),t=se(e,"size",3,24),r=se(e,"strokeWidth",3,2),i=se(e,"absoluteStrokeWidth",3,!1),o=se(e,"iconNode",19,()=>[]),c=Oe(e,["$$slots","$$events","$$legacy","name","color","size","strokeWidth","absoluteStrokeWidth","iconNode","children"]);var d=st();ze(d,E=>({...tt,...c,width:t(),height:t(),stroke:a(),"stroke-width":E,class:["lucide-icon lucide",e.name&&`lucide-${e.name}`,e.class]}),[()=>i()?Number(r())*24/Number(t()):r()]);var f=A(d);he(f,17,o,Pe,(E,w)=>{var I=de(()=>Ze(h(w),2));let l=()=>h(I)[0],m=()=>h(I)[1];var v=Le(),S=le(v);Qa(S,l,!0,(C,T)=>{ze(C,()=>({...m()}))}),O(E,v)});var _=N(f);Re(_,()=>e.children??Te),b(d),O(s,d),ce()}function rt(s,e){ue(e,!0);/**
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
 */let a=Oe(e,["$$slots","$$events","$$legacy"]);const t=[["path",{d:"M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"}],["path",{d:"M9 18c-4.51 2-5-2-7-2"}]];ta(s,ea({name:"github"},()=>a,{get iconNode(){return t},children:(r,i)=>{var o=Le(),c=le(o);Re(c,()=>e.children??Te),O(r,o)},$$slots:{default:!0}})),ce()}const nt=""+new URL("../assets/logo.uFTCCvIk.svg",import.meta.url).href;function Ge(s,e){ue(e,!0);/**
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
 */let a=Oe(e,["$$slots","$$events","$$legacy"]);const t=[["path",{d:"M18 6 6 18"}],["path",{d:"m6 6 12 12"}]];ta(s,ea({name:"x"},()=>a,{get iconNode(){return t},children:(r,i)=>{var o=Le(),c=le(o);Re(c,()=>e.children??Te),O(r,o)},$$slots:{default:!0}})),ce()}const ot="https://raw.githubusercontent.com/denk1k/hedgesage/refs/heads/main";async function sa(s,e){const a=await fetch(`${ot}/${s}`,{signal:e});if(!a.ok)throw new Error(`Could not load ${s} (HTTP ${a.status}).`);return a}const it=async s=>(await sa(s)).json(),De=async(s,e)=>(await sa(s,e)).text();let Ee;function Lt(){return Ee??=it("top_funds.json").catch(s=>{throw Ee=void 0,s}),Ee}function ra(s){const[e,...a]=s.trim().split(/\r?\n/).map(t=>[...t.matchAll(/(?:^|,)(?:"((?:[^"]|"")*)"|([^,]*))/g)].map(r=>r[1]?.replaceAll('""','"')??r[2]));return a.map(t=>Object.fromEntries(e.map((r,i)=>[r.trim(),t[i]??""])))}const na=s=>ra(s).map(({date:e,...a})=>({date:new Date(e.slice(0,10)),...Object.fromEntries(Object.entries(a).map(([t,r])=>[t,r===""?null:+r]))}));let Ce;function lt(){return Ce??=De("sec/sp500_total_return.csv").then(s=>new Map(na(s).map(e=>[+e.date,e.SP500_total_return])),s=>(Ce=void 0,console.error("The charts are shown without the S&P 500:",s),new Map)),Ce}async function Ot(s,e){const[a,t]=await Promise.all([De(`sec/backtests/${s}_backtest_values.csv`,e),lt()]);let r=null;return na(a).map(i=>({...i,index:r=t.get(+i.date)??r}))}const ut=async s=>ra(await De(`sec/allocations/${s}.csv`)).map(e=>({ticker:e.ticker,nameOfIssuer:e.nameOfIssuer,value:+e.value,shares:+e.shares,allocation_percent:+e.allocation_percent})),ct=(s,e={dateStyle:"medium"})=>new Date(s).toLocaleDateString("en-US",{...e,timeZone:"UTC"}),Pt=s=>new Intl.NumberFormat("en-US",{style:"currency",currency:"USD",notation:"compact",maximumFractionDigits:2}).format(s),ft=(s,e=1,a="negative")=>new Intl.NumberFormat("en-US",{style:"percent",minimumFractionDigits:e,maximumFractionDigits:e,signDisplay:a}).format(s).replace("-","−"),Dt=s=>(+s.toFixed(2)||0).toFixed(2).replace("-","−"),Ft=s=>s.startsWith("−"),Ve=new Map("AB AG AM AP AQR ARS AS BAMCO BB BNY CIBC CREF DE DIFC DS FIAM FIL GP HK HMI IFP II III IMC ING JAG JANA JB LGIM LIM LLLP LP LPL MAI MAK MO NA NISA NV NWAM NWI ORIX PAR PEAK6 PKO PNO SA SBI SCGE SEI SFE SSGA STRS TCI TIAA UBS UFJ UK US al Bros Co Corp et ETFs GmbH Inc Ltd Lynn plc Pte Pty Sarl AllianceBernstein AltaRock AssetMark BlackRock BofA ClariVest ClearBridge JPMorgan MetLife NatWest NetEase NewEdge PanAgora ProFund RhumbLine SignatureFD StepStone ValueAct WindAcre".split(" ").map(s=>[s.toUpperCase(),s])),vt=new Set("AM AND AS DE FOR IN OF ON THE VOOR".split(" ")),dt=s=>s.replace(/ \.(?=\W|$)| (?=,)|\/$/g,"").replace(/[A-Z0-9']+/g,(e,a,t)=>/[\w,] $/.test(t.slice(0,a))&&/^ \w/.test(t.slice(a+e.length))&&vt.has(e)?e.toLowerCase():Ve.has(e)?Ve.get(e):e.length===1||!/[AEIOUY]/.test(e)?e:e.replace(/^(MC)?(.)(.*)$/,(i,o,c,d)=>(o?"Mc":"")+c+d.toLowerCase()));class pt extends Map{#e=new Map;#a=oe(0);#t=oe(0);#n=Ue||-1;constructor(e){if(super(),e){for(var[a,t]of e)super.set(a,t);this.#t.v=super.size}}#s(e){return Ue===this.#n?oe(e):Ie(e)}has(e){var a=this.#e,t=a.get(e);if(t===void 0){var r=super.get(e);if(r!==void 0)t=this.#s(0),a.set(e,t);else return h(this.#a),!1}return h(t),!0}forEach(e,a){this.#r(),super.forEach(e,a)}get(e){var a=this.#e,t=a.get(e);if(t===void 0){var r=super.get(e);if(r!==void 0)t=this.#s(0),a.set(e,t);else{h(this.#a);return}}return h(t),super.get(e)}set(e,a){var t=this.#e,r=t.get(e),i=super.get(e),o=super.set(e,a),c=this.#a;if(r===void 0)r=this.#s(0),t.set(e,r),B(this.#t,super.size),te(c);else if(i!==a){te(r);var d=c.reactions===null?null:new Set(c.reactions),f=d===null||!r.reactions?.every(_=>d.has(_));f&&te(c)}return o}delete(e){var a=this.#e,t=a.get(e),r=super.delete(e);return t!==void 0&&(a.delete(e),B(this.#t,super.size),B(t,-1),te(this.#a)),r}clear(){if(super.size!==0){super.clear();var e=this.#e;B(this.#t,0);for(var a of e.values())B(a,-1);te(this.#a),e.clear()}}#r(){h(this.#a);var e=this.#e;if(this.#t.v!==e.size){for(var a of super.keys())if(!e.has(a)){var t=this.#s(0);e.set(a,t)}}for([,t]of this.#e)h(t)}keys(){return h(this.#a),super.keys()}values(){return this.#r(),super.values()}entries(){return this.#r(),super.entries()}[Symbol.iterator](){return this.entries()}get size(){return h(this.#t),super.size}}const K=new pt,ht=(s,e,a)=>K.has(s)?K.delete(s):K.set(s,{...e,reported:a}),ve=za({by:"sharpe_ratio_copy_scaled"});var _t=U('<span class="count svelte-qab2ug"> </span>'),mt=U("<option> </option>"),gt=U('<p class="muted svelte-qab2ug"> </p>'),bt=(s,e,a)=>ht(e(),a()),wt=U('<li class="svelte-qab2ug"><div><a> </a> <!></div> <span class="number"> </span> <button class="button icon bare edge svelte-qab2ug" type="button"><!></button></li>'),St=U('<div class="weighting svelte-qab2ug"><label for="weighting">Weight by</label> <select id="weighting" class="field"></select></div> <ul class="svelte-qab2ug"></ul> <div class="foot svelte-qab2ug"><p class="muted svelte-qab2ug">The file lists every stock these funds last reported, with its share of the portfolio.</p> <button class="button primary" type="button"> </button> <p class="loss svelte-qab2ug" role="status"> </p></div>',1),At=U('<p class="none svelte-qab2ug">No funds yet. Add them with the + in the <a>list of funds</a>.</p>'),Et=U('<button type="button">Create a portfolio<!></button>  <dialog aria-labelledby="portfolio-title" class="svelte-qab2ug"><div class="panel svelte-qab2ug"><div class="head svelte-qab2ug"><h2 id="portfolio-title">Create a portfolio</h2> <button class="button icon bare edge" type="button" aria-label="Close"><!></button></div> <!></div></dialog>',1);function Ct(s,e){ue(e,!0);const a={even:"Distribute Evenly",sharpe_ratio_fund:"Sharpe Ratio (Original)",calmar_ratio_fund:"Calmar Ratio (Original)",total_return_fund:"Total Return (Original)",sharpe_ratio_copy:"Sharpe Ratio (Copied)",calmar_ratio_copy:"Calmar Ratio (Copied)",total_return_copy:"Total Return (Copied)",sharpe_ratio_copy_scaled:"Sharpe Ratio (Copied Scaled)",calmar_ratio_copy_scaled:"Calmar Ratio (Copied Scaled)",total_return_copy_scaled:"Total Return (Copied Scaled)"};let t,r=oe(!1),i=oe("");const o=de(()=>[...K].map(([n,u])=>({cik:n,fund:u,name:dt(u.name)}))),c=de(()=>{const n=h(o).map(({fund:p})=>ve.by==="even"?1:Math.max(0,p.backtest_results?.[ve.by]??0)),u=n.reduce((p,k)=>p+k,0);return n.map(p=>u?p/u:1/n.length)});async function d(){B(i,""),B(r,!0);const n=await Promise.all(h(o).map(({cik:g})=>ut(g).catch(()=>[])));B(r,!1);const u=n.map(g=>g.filter(({ticker:L})=>L&&L!=="N/A")),p=h(o).filter((g,L)=>!u[L].length).map(({name:g})=>g);if(p.length){B(i,`Found nothing to buy in the latest report of ${p.join(" and ")}. Remove ${p.length>1?"them":"it"} or try again.`);return}const k=new Map;u.forEach((g,L)=>{const z=g.reduce((P,{allocation_percent:x})=>P+x,0);for(const{ticker:P,allocation_percent:x}of g)k.set(P,(k.get(P)??0)+x/z*h(c)[L])});const F=["Ticker,Percentage Allocation",...[...k].map(g=>g.join(","))].join(`
`),M=document.createElement("a");M.href=URL.createObjectURL(new Blob([F],{type:"text/csv;charset=utf-8;"})),M.download="portfolio_allocations.csv",M.click(),URL.revokeObjectURL(M.href)}var f=Et(),_=le(f);let E;_.__click=()=>t.showModal();var w=N(A(_));{var I=n=>{var u=_t(),p=A(u,!0);b(u),H(()=>G(p,K.size)),O(n,u)};Se(w,n=>{K.size&&n(I)})}b(_);var l=N(_,2);l.__click=n=>n.target===t&&t.close();var m=A(l),v=A(m),S=N(A(v),2);S.__click=()=>t.close();var C=A(S);Ge(C,{size:20}),b(S),b(v);var T=N(v,2);{var D=n=>{var u=St(),p=le(u),k=N(A(p),2);he(k,21,()=>Object.entries(a),Pe,(x,q)=>{var j=de(()=>Ze(h(q),2));let Y=()=>h(j)[0],Q=()=>h(j)[1];var W=mt(),Z=A(W,!0);b(W);var X={};H(()=>{G(Z,Q()),X!==(X=Y())&&(W.value=(W.__value=Y())??"")}),O(x,W)}),b(k),b(p);var F=N(p,2);he(F,23,()=>h(o),({cik:x,fund:q,name:j})=>x,(x,q,j)=>{let Y=()=>h(q).cik,Q=()=>h(q).fund,W=()=>h(q).name;var Z=wt(),X=A(Z),ee=A(X);ee.__click=()=>t.close();var oa=A(ee,!0);b(ee);var ia=N(ee,2);{var la=ae=>{var be=gt(),fa=A(be);b(be),H(va=>G(fa,`Holdings of ${va??""}`),[()=>ct(Q().reported)]),O(ae,be)};Se(ia,ae=>{Q().reported&&ae(la)})}b(X);var ge=N(X,2),ua=A(ge,!0);b(ge);var fe=N(ge,2);fe.__click=[bt,Y,Q];var ca=A(fe);Ge(ca,{size:16}),b(fe),b(Z),H(ae=>{J(ee,"href",`${ie??""}/funds/${Y()??""}`),G(oa,W()),G(ua,ae),J(fe,"aria-label",`Remove ${W()??""}`)},[()=>ft(h(c)[h(j)])]),O(x,Z)}),b(F);var M=N(F,2),g=N(A(M),2);g.__click=d;var L=A(g,!0);b(g);var z=N(g,2),P=A(z,!0);b(z),b(M),H(()=>{g.disabled=h(r),G(L,h(r)?"Loading…":"Download CSV"),G(P,h(i))}),ja(k,()=>ve.by,x=>ve.by=x),O(n,u)},y=n=>{var u=At(),p=N(A(u));p.__click=()=>t.close(),Ga(),b(u),H(()=>J(p,"href",`${ie??""}/`)),O(n,u)};Se(T,n=>{h(o).length?n(D):n(y,!1)})}b(m),b(l),Ka(l,n=>t=n,()=>t),H(n=>E=Va(_,1,"button",null,E,n),[()=>({primary:K.size})]),Wa("close",l,()=>B(i,"")),O(s,f),ce()}qa(["click"]);var yt=U('<a class="svelte-tywnaw"> </a>'),It=U('<header class="svelte-tywnaw"><div class="container svelte-tywnaw"><a class="logo svelte-tywnaw" aria-label="HedgeSage"><svg viewBox="10 32 759 206" aria-hidden="true" class="svelte-tywnaw"><use></use></svg></a> <nav aria-label="Main" class="svelte-tywnaw"></nav> <!> <a class="button icon bare edge" href="https://github.com/denk1k/hedgesage" aria-label="Source code on GitHub"><!></a></div></header>');function $t(s,e){ue(e,!1);const a=[{path:"/",label:"Funds"},{path:"/walk-forward",label:"Walk-forward test"}];Za();var t=It(),r=A(t),i=A(r),o=A(i),c=A(o);b(o),b(i);var d=N(i,2);he(d,5,()=>a,Pe,(w,I)=>{let l=()=>h(I).path,m=()=>h(I).label;var v=yt(),S=A(v,!0);b(v),H(()=>{J(v,"href",`${ie??""}${l()??""}`),J(v,"aria-current",at.url.pathname===ie+l()?"page":void 0),G(S,m())}),O(w,v)}),b(d);var f=N(d,2);Ct(f,{});var _=N(f,2),E=A(_);rt(E,{size:20}),b(_),b(r),b(t),H(()=>{J(i,"href",`${ie??""}/`),J(c,"href",`${nt}#logo`)}),O(s,t),ce()}export{$t as H,ta as I,Ge as X,it as a,Ot as b,ct as c,K as d,he as e,dt as f,Ft as g,ft as h,Pe as i,Pt as j,na as k,Lt as l,De as m,Dt as n,ut as o,at as p,ht as t};
