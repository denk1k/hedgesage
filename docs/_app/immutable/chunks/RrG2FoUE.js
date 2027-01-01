import{aJ as ze,ai as fe,aa as Ge,a2 as Qe,ao as Ee,R as Fe,a_ as Ye,aM as ea,aK as aa,ap as Ve,p as le,k as X,a as R,o as we,q as Me,b,c as ne,e as Ke,f as T,d as m,s as x,r as u,t as N,g as e,u as P,i as ee,ac as he,ab as ta,j as J,aw as ra,n as sa,l as Ue}from"./shxqFNk3.js";import"./DsnmJJEf.js";import{s as Oe,r as Ie,p as He,i as z}from"./DIysBmSk.js";import{I as Re,h as xe,n as De,e as H,j as Se,i as W,c as ke,g as la,o as na}from"./B3tbTKuD.js";import{s as A,o as oa}from"./Blqm7ik2.js";import{a as ae,b as qe,s as C,d as Ae}from"./B213QjT_.js";import{m as ca,c as ia,b as va,u as da,d as _a,a as ua,n as fa}from"./DY5UKdPq.js";import{b as ha}from"./BMM0j6QI.js";function Ga(t,r,n=r){var f=new WeakSet;ze(t,"input",async i=>{var v=i?t.defaultValue:t.value;if(v=Ce(t)?Le(v):v,n(v),fe!==null&&f.add(fe),await Ge(),v!==(v=r())){var _=t.selectionStart,S=t.selectionEnd;t.value=v??"",S!==null&&(t.selectionStart=_,t.selectionEnd=Math.min(S,t.value.length))}}),(Fe&&t.defaultValue!==t.value||Qe(r)==null&&t.value)&&(n(Ce(t)?Le(t.value):t.value),fe!==null&&f.add(fe)),Ee(()=>{var i=r();if(t===document.activeElement){var v=Ye??fe;if(f.has(v))return}Ce(t)&&i===Le(t.value)||t.type==="date"&&!i&&!t.value||i!==t.value&&(t.value=i??"")})}const Be=new Set;function Qa(t,r,n,f,i=f){var v=n.getAttribute("type")==="checkbox",_=t;let S=!1;if(r!==null)for(var O of r)_=_[O]??=[];_.push(n),ze(n,"change",()=>{var h=n.__value;v&&(h=je(_,h,n.checked)),i(h)},()=>i(v?[]:null)),Ee(()=>{var h=f();if(Fe&&n.defaultChecked!==n.checked){S=!0;return}v?(h=h||[],n.checked=h.includes(n.__value)):n.checked=ea(n.__value,h)}),aa(()=>{var h=_.indexOf(n);h!==-1&&_.splice(h,1)}),Be.has(_)||(Be.add(_),Ve(()=>{_.sort((h,w)=>h.compareDocumentPosition(w)===4?-1:1),Be.delete(_)})),Ve(()=>{if(S){var h;if(v)h=je(_,h,n.checked);else{var w=_.find(k=>k.checked);h=w?.__value}i(h)}})}function je(t,r,n){for(var f=new Set,i=0;i<t.length;i+=1)t[i].checked&&f.add(t[i].__value);return n||f.delete(r),Array.from(f)}function Ce(t){var r=t.type;return r==="number"||r==="range"}function Le(t){return t===""?null:+t}function ba(t,r){le(r,!0);/**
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
 */let n=Ie(r,["$$slots","$$events","$$legacy"]);const f=[["path",{d:"M12 5v14"}],["path",{d:"m19 12-7 7-7-7"}]];Re(t,Oe({name:"arrow-down"},()=>n,{get iconNode(){return f},children:(i,v)=>{var _=X(),S=R(_);we(S,()=>r.children??Me),b(i,_)},$$slots:{default:!0}})),ne()}const We={copy:{label:"Copied",rebalances:"Rebalances on filing dates",explanation:"Buys the fund’s reported holdings on the day each filing is published, up to 45 days after the quarter ends. Bonds and anything else without a price stay in cash.",color:"var(--series-copy)"},copy_scaled:{label:"Copied (Scaled)",rebalances:"Rebalances on filing dates, scaled to 100%",explanation:"Like “Copied”, but scaled up so that the holdings with a price add up to 100% of the portfolio.",color:"var(--series-copy-scaled)"},fund:{label:"Original",rebalances:"Rebalances at the end of the quarter",explanation:"Buys the reported holdings on the last day of the quarter, before anyone could copy them. This is not the fund’s own return: filings leave out shorts, options, foreign stocks, cash and fees.",color:"var(--series-fund)"}},ma=Object.keys(We),Ne={total_return:{label:"Total",format:t=>xe(t,0,"exceptZero")},annualized_return:{label:"Per year",format:t=>xe(t)},sharpe_ratio:{label:"Sharpe",format:De},calmar_ratio:{label:"Calmar",format:De},max_drawdown:{label:"Deepest fall",format:t=>xe(t)}},ga=Object.keys(Ne);function Ya(t,r){le(r,!0);/**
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
 */let n=Ie(r,["$$slots","$$events","$$legacy"]);const f=[["path",{d:"M5 12h14"}],["path",{d:"M12 5v14"}]];Re(t,Oe({name:"plus"},()=>n,{get iconNode(){return f},children:(i,v)=>{var _=X(),S=R(_);we(S,()=>r.children??Me),b(i,_)},$$slots:{default:!0}})),ne()}function pa(t,r,n,f){const i=t.currentTarget.getBoundingClientRect();J(r,e(n).invert((t.clientX-i.left)/i.width*e(f)))}var ya=T('<span><span class="key"></span> <b> </b></span>'),xa=he('<line></line><text dy="0.32em" text-anchor="end"> </text>',1),ka=he('<text text-anchor="middle"> </text>'),qa=he("<path></path>"),Sa=he('<circle r="4.5"></circle>'),wa=he('<line class="hovered" y1="0"></line><!>',1),Ma=T('<div class="readout"><!> <time class="muted"> </time></div> <div><svg class="chart" role="img"><!><!><!><!></svg></div>',1);function et(t,r){le(r,!0);let n=He(r,"tall",3,!1);const f=ma.map(a=>({key:`PortfolioValue_${a}`,...We[a]})),i={key:"index",label:"S&P 500 with dividends",color:"var(--series-benchmark)"};let v=ee(1e3);const _=52,S=6,O=P(()=>n()&&e(v)>640?400:300),h=P(()=>e(O)-28),w=P(()=>`PortfolioValue_${r.selected}`),k=P(()=>{const a=d=>d[e(w)]!==null&&d.index!==null,s=r.points.find(a),l=d=>d.index/s.index*s[e(w)];return r.points.map(d=>({...d,index:a(d)?l(d):null}))}),Z=P(()=>[e(k)[0].date,e(k)[e(k).length-1].date]),te=P(()=>e(k).flatMap(a=>[...f,i].map(({key:s})=>a[s])).filter(a=>a!==null)),be=P(()=>Math.min(...e(te))),oe=P(()=>Math.max(...e(te))),$=P(()=>da(e(Z),[_,e(v)-S])),Q=P(()=>_a([e(be),e(oe)],[e(h)-8,8])),me=P(()=>[i,...f.filter(({key:a})=>a!==e(w)),...f.filter(({key:a})=>a===e(w))].map(({key:a,color:s})=>({key:a,color:s,d:ua(l=>e($)(l.date),l=>e(Q)(l[a])).defined(l=>l[a]!==null)(e(k))})));let q=ee(null);const B=P(()=>e(q)&&fa(e(k),e(q))),U=P(()=>e(k).findLast(a=>f.every(({key:s})=>a[s]!==null))??e(k)[e(k).length-1]),E=P(()=>e(B)??e(U));var ge=Ma(),ce=R(ge),ie=m(ce);H(ie,17,()=>[...f,i],W,(a,s)=>{let l=()=>e(s).key,d=()=>e(s).label,o=()=>e(s).color;var c=ya();let p;var y=m(c);let g;var L=x(y),D=x(L),j=m(D,!0);u(D),u(c),N((I,V,K)=>{p=ae(c,1,"",null,p,I),g=qe(y,"",g,V),A(L,` ${d()??""} `),A(j,K)},[()=>({muted:l()!==e(w)&&l()!==i.key}),()=>({background:o()}),()=>e(E)[l()]===null?"N/A":Se(e(E)[l()])]),b(a,c)});var ve=x(ie,2),re=m(ve,!0);u(ve),u(ce);var se=x(ce,2),F=m(se);F.__pointermove=[pa,q,$,v];var de=m(F);H(de,17,()=>ca(e(be),e(oe)),W,(a,s)=>{var l=xa(),d=R(l);C(d,"x1",_);var o=x(d);C(o,"x",_-8);var c=m(o,!0);u(o),N((p,y,g,L)=>{C(d,"x2",e(v)-S),C(d,"y1",p),C(d,"y2",y),C(o,"y",g),A(c,L)},[()=>e(Q)(e(s)),()=>e(Q)(e(s)),()=>e(Q)(e(s)),()=>Se(e(s))]),b(a,l)});var _e=x(de);H(_e,17,()=>e($).ticks(e(v)<640?4:8),W,(a,s)=>{var l=ka(),d=m(l,!0);u(l),N((o,c)=>{C(l,"x",o),C(l,"y",e(O)-6),A(d,c)},[()=>e($)(e(s)),()=>ia(e(s),e(Z))]),b(a,l)});var pe=x(_e);H(pe,17,()=>e(me),W,(a,s)=>{let l=()=>e(s).key,d=()=>e(s).color,o=()=>e(s).d;var c=qa();let p,y;N((g,L)=>{C(c,"d",o()),p=ae(c,0,"svelte-1hx4dq3",null,p,g),y=qe(c,"",y,L)},[()=>({selected:l()===e(w)}),()=>({stroke:d()})]),b(a,c)});var Pe=x(pe);{var M=a=>{var s=wa(),l=R(s),d=x(l);H(d,17,()=>e(me),W,(o,c)=>{let p=()=>e(c).key,y=()=>e(c).color;var g=X(),L=R(g);{var D=j=>{var I=Sa();let V;N((K,Y,ue)=>{C(I,"cx",K),C(I,"cy",Y),V=qe(I,"",V,ue)},[()=>e($)(e(B).date),()=>e(Q)(e(B)[p()]),()=>({fill:y()})]),b(j,I)};z(L,j=>{e(B)[p()]!==null&&j(D)})}b(o,g)}),N((o,c)=>{C(l,"x1",o),C(l,"x2",c),C(l,"y2",e(h))},[()=>e($)(e(B).date),()=>e($)(e(B).date)]),b(a,s)};z(Pe,a=>{e(B)&&a(M)})}u(F),u(se),N((a,s,l,d)=>{C(ve,"datetime",a),A(re,s),C(F,"viewBox",`0 0 ${e(v)??""} ${e(O)??""}`),C(F,"aria-label",`Value of the three strategies and of the same money in the S&P 500 from ${l??""} to ${d??""}, on a logarithmic scale`)},[()=>e(E).date.toISOString().slice(0,10),()=>ke(e(E).date),()=>ke(e(Z)[0]),()=>ke(e(Z)[1])]),ta("pointerleave",F,()=>J(q,null)),va(se,"clientWidth",a=>J(v,a)),b(t,ge),ne()}Ke(["pointermove"]);var Pa=T('<td><span class="label svelte-1ggd9sd"> </span> </td>');function at(t,r){le(r,!0);var n=X(),f=R(n);H(f,17,()=>ga,W,(i,v)=>{const _=P(()=>r.fund.backtest_results?.[`${e(v)}_${r.metric}`]??null),S=P(()=>e(_)===null?"N/A":Ne[e(v)].format(e(_)));var O=Pa();let h;var w=m(O),k=m(w,!0);u(w);var Z=x(w);u(O),N(te=>{h=ae(O,1,`number ${e(v)??""}`,"svelte-1ggd9sd",h,te),A(k,Ne[e(v)].label),A(Z,` ${e(S)??""}`)},[()=>({sorted:e(v)===r.sortedBy,loss:e(v).endsWith("return")&&la(e(S))})]),b(i,O)}),b(t,n),ne()}function Aa(t,r){le(r,!0);/**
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
 */let n=Ie(r,["$$slots","$$events","$$legacy"]);const f=[["path",{d:"m5 12 7-7 7 7"}],["path",{d:"M12 19V5"}]];Re(t,Oe({name:"arrow-up"},()=>n,{get iconNode(){return f},children:(i,v)=>{var _=X(),S=R(_);we(S,()=>r.children??Me),b(i,_)},$$slots:{default:!0}})),ne()}var Ba=T('<p role="alert" class="svelte-1bqn7e4">The holdings could not be loaded.</p> <button class="button svelte-1bqn7e4" type="button">Retry</button>',1),Ca=T('<span class="svelte-1bqn7e4"> <!>.</span>'),La=T("<th> </th>"),Na=(t,r,n)=>r(n()),Oa=T('<th><button type="button" class="svelte-1bqn7e4"> <!></button></th>'),Ia=T('<td class="value svelte-1bqn7e4"><span class="full svelte-1bqn7e4"> </span> <span class="short svelte-1bqn7e4"> </span></td> <td class="shares svelte-1bqn7e4"> </td>',1),Ra=T('<tr class="svelte-1bqn7e4"><th scope="row" class="ticker svelte-1bqn7e4"> </th><td class="nameOfIssuer svelte-1bqn7e4"> </td><td class="allocation_percent svelte-1bqn7e4"><span class="bar svelte-1bqn7e4"></span> </td><!></tr>'),Ta=T("<td>&nbsp;</td>"),Va=T('<tr aria-hidden="true" class="svelte-1bqn7e4"></tr>'),Ua=T("<a> </a>"),Da=(t,r,n)=>J(r,e(r)+n),ja=T('<button class="button" type="button"> </button> <span class="muted svelte-1bqn7e4"> </span>',1),za=T('<p class="more svelte-1bqn7e4"><!></p>'),Ea=T('<p class="muted svelte-1bqn7e4"><!> <span class="svelte-1bqn7e4"><!></span></p> <table><thead class="svelte-1bqn7e4"><tr class="svelte-1bqn7e4"></tr></thead><tbody class="svelte-1bqn7e4"></tbody></table> <!>',1);function tt(t,r){le(r,!0);let n=He(r,"compact",3,!1),f=ee(void 0),i=ee(!1);async function v(){J(i,!1);try{J(f,await na(r.cik))}catch{J(i,!0)}}oa(v);const _=P(()=>[{key:"ticker",label:"Ticker"},{key:"nameOfIssuer",label:"Company"},{key:"allocation_percent",label:"Share"},{key:"value",label:"Value"},{key:"shares",label:"Shares held"}].slice(0,n()?3:5)),S=500;let O=ee(ra(n()?6:100)),h=ee("allocation_percent"),w=ee(!1);const k=P(()=>[...e(f)??[]].sort((q,B)=>{const[U,E]=[q[e(h)],B[e(h)]];return(typeof U=="string"?U.localeCompare(E):U-E)*(e(w)?1:-1)})),Z=P(()=>e(k).reduce((q,{value:B})=>q+B,0)),te=P(()=>e(k).reduce((q,{allocation_percent:B})=>Math.max(q,B),0));function be(q){J(w,q===e(h)?!e(w):q==="ticker"||q==="nameOfIssuer",!0),J(h,q,!0)}var oe=X(),$=R(oe);{var Q=q=>{var B=Ba(),U=x(R(B),2);U.__click=v,b(q,B)},me=q=>{var B=Ea(),U=R(B),E=m(U);{var ge=M=>{var a=Ca(),s=m(a),l=x(s);{var d=o=>{var c=Ue();N(p=>A(c,` on ${p??""}`),[()=>ke(r.reported)]),b(o,c)};z(l,o=>{r.reported&&o(d)})}sa(),u(a),N((o,c)=>A(s,`${o??""} in ${c??""}
                ${e(k).length===1?"position":"positions"}`),[()=>Se(e(Z)),()=>e(k).length.toLocaleString("en-US")]),b(M,a)},ce=M=>{var a=Ue("Loading the holdings…");b(M,a)};z(E,M=>{e(f)?M(ge):M(ce,!1)})}var ie=x(E,2),ve=m(ie);we(ve,()=>r.children??Me),u(ie),u(U);var re=x(U,2);let se;var F=m(re),de=m(F);H(de,21,()=>e(_),W,(M,a)=>{let s=()=>e(a).key,l=()=>e(a).label;var d=X(),o=R(d);{var c=y=>{var g=La(),L=m(g,!0);u(g),N(()=>{ae(g,1,Ae(s()),"svelte-1bqn7e4"),A(L,l())}),b(y,g)},p=y=>{var g=Oa(),L=m(g);L.__click=[Na,be,s];var D=m(L),j=x(D);{var I=V=>{var K=X(),Y=R(K);{var ue=G=>{Aa(G,{size:14})},ye=G=>{ba(G,{size:14})};z(Y,G=>{e(w)?G(ue):G(ye,!1)})}b(V,K)};z(j,V=>{s()===e(h)&&V(I)})}u(L),u(g),N(()=>{ae(g,1,Ae(s()),"svelte-1bqn7e4"),C(g,"aria-sort",s()===e(h)?e(w)?"ascending":"descending":void 0),A(D,`${l()??""} `)}),b(y,g)};z(o,y=>{n()?y(c):y(p,!1)})}b(M,d)}),u(de),u(F);var _e=x(F);H(_e,21,()=>e(k).slice(0,e(O)),W,(M,a)=>{var s=Ra(),l=m(s),d=m(l,!0);u(l);var o=x(l),c=m(o,!0);u(o);var p=x(o),y=m(p);let g;var L=x(y);u(p);var D=x(p);{var j=I=>{var V=Ia(),K=R(V),Y=m(K),ue=m(Y);u(Y);var ye=x(Y,2),G=m(ye,!0);u(ye),u(K);var Te=x(K,2),$e=m(Te,!0);u(Te),N((Je,Xe,Ze)=>{A(ue,`$${Je??""}`),A(G,Xe),A($e,Ze)},[()=>e(a).value.toLocaleString("en-US",{maximumFractionDigits:0}),()=>Se(e(a).value),()=>e(a).shares.toLocaleString("en-US")]),b(I,V)};z(D,I=>{n()||I(j)})}u(s),N((I,V)=>{A(d,e(a).ticker||"N/A"),A(c,e(a).nameOfIssuer),g=qe(y,"",g,I),A(L,` ${V??""}`)},[()=>({"--length":e(a).allocation_percent/e(te)}),()=>xe(e(a).allocation_percent/100,2)]),b(M,s)},M=>{var a=X(),s=R(a);H(s,17,()=>e(f)?[]:Array(6),W,(l,d)=>{var o=Va();H(o,21,()=>e(_),W,(c,p)=>{let y=()=>e(p).key;var g=Ta();N(()=>ae(g,1,Ae(y()),"svelte-1bqn7e4")),b(c,g)}),u(o),b(l,o)}),b(M,a)}),u(_e),u(re);var pe=x(re,2);{var Pe=M=>{var a=za(),s=m(a);{var l=o=>{var c=Ua(),p=m(c);u(c),N(y=>{C(c,"href",`${ha??""}/funds/${r.cik??""}`),A(p,`All ${y??""} positions`)},[()=>e(k).length.toLocaleString("en-US")]),b(o,c)},d=o=>{var c=ja(),p=R(c);p.__click=[Da,O,S];var y=m(p);u(p);var g=x(p,2),L=m(g);u(g),N((D,j,I)=>{A(y,`Show ${D??""} more`),A(L,`${j??""} of ${I??""} positions shown`)},[()=>Math.min(S,e(k).length-e(O)),()=>e(O).toLocaleString("en-US"),()=>e(k).length.toLocaleString("en-US")]),b(o,c)};z(s,o=>{n()?o(l):o(d,!1)})}u(a),b(M,a)};z(pe,M=>{e(k).length>e(O)&&M(Pe)})}N(M=>se=ae(re,1,"svelte-1bqn7e4",null,se,M),[()=>({compact:n()})]),b(q,B)};z($,q=>{e(i)?q(Q):q(me,!1)})}b(t,oe),ne()}Ke(["click"]);export{ba as A,et as B,at as F,tt as H,Ya as P,ga as a,Qa as b,ma as c,Ga as d,Ne as f,We as m};
