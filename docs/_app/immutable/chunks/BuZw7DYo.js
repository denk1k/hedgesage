import{aM as He,z as be,aj as ea,ab as aa,as as Ke,v as We,b1 as ta,aP as ra,aN as sa,at as ze,p as ce,c as Y,f as D,H as Ne,I as Be,b as _,d as ve,D as Ge,j as R,l as m,k as p,r as f,i as C,g as e,u as P,s as se,al as me,ak as la,e as Q,a as na,G as oa,F as Se}from"./DN2iW879.js";import"./DsnmJJEf.js";import{s as De,r as Re,p as Xe,i as j}from"./D4TyZSU3.js";import{I as Ue,g as we,x as Fe,e as H,j as Ae,i as K,m as ca,q as va,b as Pe,h as ia,u as da,r as _a,o as ua,n as fa,d as ha,y as ba}from"./Dcn8LAlv.js";import{s as M,o as ma}from"./FbSCi8tN.js";import{a as le,b as Me,s as N,d as Le}from"./CfeQFARy.js";import{b as ga}from"./DF7r7etg.js";function et(a,r,l=r){var h=new WeakSet;He(a,"input",async v=>{var i=v?a.defaultValue:a.value;if(i=Ie(a)?Te(i):i,l(i),be!==null&&h.add(be),await ea(),i!==(i=r())){var u=a.selectionStart,q=a.selectionEnd;a.value=i??"",q!==null&&(a.selectionStart=u,a.selectionEnd=Math.min(q,a.value.length))}}),(We&&a.defaultValue!==a.value||aa(r)==null&&a.value)&&(l(Ie(a)?Te(a.value):a.value),be!==null&&h.add(be)),Ke(()=>{var v=r();if(a===document.activeElement){var i=ta??be;if(h.has(i))return}Ie(a)&&v===Te(a.value)||a.type==="date"&&!v&&!a.value||v!==a.value&&(a.value=v??"")})}const Oe=new Set;function at(a,r,l,h,v=h){var i=l.getAttribute("type")==="checkbox",u=a;let q=!1;if(r!==null)for(var T of r)u=u[T]??=[];u.push(l),He(l,"change",()=>{var b=l.__value;i&&(b=Ee(u,b,l.checked)),v(b)},()=>v(i?[]:null)),Ke(()=>{var b=h();if(We&&l.defaultChecked!==l.checked){q=!0;return}i?(b=b||[],l.checked=b.includes(l.__value)):l.checked=ra(l.__value,b)}),sa(()=>{var b=u.indexOf(l);b!==-1&&u.splice(b,1)}),Oe.has(u)||(Oe.add(u),ze(()=>{u.sort((b,S)=>b.compareDocumentPosition(S)===4?-1:1),Oe.delete(u)})),ze(()=>{if(q){var b;if(i)b=Ee(u,b,l.checked);else{var S=u.find(g=>g.checked);b=S?.__value}v(b)}})}function Ee(a,r,l){for(var h=new Set,v=0;v<a.length;v+=1)a[v].checked&&h.add(a[v].__value);return l||h.delete(r),Array.from(h)}function Ie(a){var r=a.type;return r==="number"||r==="range"}function Te(a){return a===""?null:+a}function tt(a,r){ce(r,!0);/**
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
 */let l=Re(r,["$$slots","$$events","$$legacy"]);const h=[["path",{d:"M5 12h14"}],["path",{d:"M12 5v14"}]];Ue(a,De({name:"plus"},()=>l,{get iconNode(){return h},children:(v,i)=>{var u=Y(),q=D(u);Ne(q,()=>r.children??Be),_(v,u)},$$slots:{default:!0}})),ve()}const Ze={copy:{label:"Copied",rebalances:"Rebalances on filing dates",explanation:"Buys the fund’s reported holdings on the day each filing is published, up to 45 days after the quarter ends. Bonds and anything else without a price stay in cash.",color:"var(--series-copy)"},copy_scaled:{label:"Copied (Scaled)",rebalances:"Rebalances on filing dates, scaled to 100%",explanation:"Like “Copied”, but scaled up so that the holdings with a price add up to 100% of the portfolio.",color:"var(--series-copy-scaled)"},fund:{label:"Original",rebalances:"Rebalances at the end of the quarter",explanation:"Buys the reported holdings on the last day of the quarter, before anyone could copy them. This is not the fund’s own return: filings leave out shorts, options, foreign stocks, cash and fees.",color:"var(--series-fund)"}},pa=Object.keys(Ze),Ve={total_return:{label:"Total",format:a=>we(a,0,"exceptZero")},annualized_return:{label:"Per year",format:a=>we(a)},sharpe_ratio:{label:"Sharpe",format:Fe},calmar_ratio:{label:"Calmar",format:Fe},max_drawdown:{label:"Deepest fall",format:a=>we(a)}},ya=Object.keys(Ve);function xa(a,r,l,h){const v=a.currentTarget.getBoundingClientRect();Q(r,e(l).invert((a.clientX-v.left)/v.width*e(h)))}var ka=R('<span><span class="key"></span> <b> </b></span>'),qa=me('<line></line><text dy="0.32em" text-anchor="end"> </text>',1),Sa=me('<text text-anchor="middle"> </text>'),wa=me("<path></path>"),Pa=me('<circle r="4.5"></circle>'),Ma=me('<line class="hovered" y1="0"></line><!>',1),Aa=R('<div class="readout"><!> <time class="muted"> </time></div> <div><svg class="chart" role="img"><!><!><!><!></svg></div>',1);function rt(a,r){ce(r,!0);let l=Xe(r,"tall",3,!1);const h=pa.map(n=>({key:`PortfolioValue_${n}`,...Ze[n]})),v={key:"index",label:"S&P 500 with dividends",color:"var(--series-benchmark)"};let i=se(1e3);const u=52,q=6,T=P(()=>l()&&e(i)>640?400:300),b=P(()=>e(T)-28),S=P(()=>`PortfolioValue_${r.selected}`),g=P(()=>{const n=t=>t[e(S)]!==null&&t.index!==null,o=r.points.find(n),s=t=>t.index/o.index*o[e(S)];return r.points.map(t=>({...t,index:n(t)?s(t):null}))}),$=P(()=>[e(g)[0].date,e(g)[e(g).length-1].date]),ne=P(()=>e(g).flatMap(n=>[...h,v].map(({key:o})=>n[o])).filter(n=>n!==null)),ge=P(()=>Math.min(...e(ne))),ie=P(()=>Math.max(...e(ne))),W=P(()=>da(e($),[u,e(i)-q])),te=P(()=>_a([e(ge),e(ie)],[e(b)-8,8])),pe=P(()=>[v,...h.filter(({key:n})=>n!==e(S)),...h.filter(({key:n})=>n===e(S))].map(({key:n,color:o})=>({key:n,color:o,d:ua(s=>e(W)(s.date),s=>e(te)(s[n])).defined(s=>s[n]!==null)(e(g))})));let y=se(null);const A=P(()=>e(y)&&fa(e(g),e(y))),z=P(()=>e(g).findLast(n=>h.every(({key:o})=>n[o]!==null))??e(g)[e(g).length-1]),F=P(()=>e(A)??e(z));var ye=Aa(),de=D(ye),_e=m(de);H(_e,17,()=>[...h,v],K,(n,o)=>{let s=()=>e(o).key,t=()=>e(o).label,c=()=>e(o).color;var d=ka();let w;var k=m(d);let I;var B=p(k),V=p(B),x=m(V,!0);f(V),f(d),C((U,Z,re)=>{w=le(d,1,"",null,w,U),I=Me(k,"",I,Z),M(B,` ${t()??""} `),M(x,re)},[()=>({muted:s()!==e(S)&&s()!==v.key}),()=>({background:c()}),()=>e(F)[s()]===null?"N/A":Ae(e(F)[s()])]),_(n,d)});var ue=p(_e,2),xe=m(ue,!0);f(ue),f(de);var fe=p(de,2),ee=m(fe);ee.__pointermove=[xa,y,W,i];var ke=m(ee);H(ke,17,()=>ca(e(ge),e(ie)),K,(n,o)=>{var s=qa(),t=D(s);N(t,"x1",u);var c=p(t);N(c,"x",u-8);var d=m(c,!0);f(c),C((w,k,I,B)=>{N(t,"x2",e(i)-q),N(t,"y1",w),N(t,"y2",k),N(c,"y",I),M(d,B)},[()=>e(te)(e(o)),()=>e(te)(e(o)),()=>e(te)(e(o)),()=>Ae(e(o))]),_(n,s)});var L=p(ke);H(L,17,()=>e(W).ticks(e(i)<640?4:8),K,(n,o)=>{var s=Sa(),t=m(s,!0);f(s),C((c,d)=>{N(s,"x",c),N(s,"y",e(T)-6),M(t,d)},[()=>e(W)(e(o)),()=>va(e(o),e($))]),_(n,s)});var O=p(L);H(O,17,()=>e(pe),K,(n,o)=>{let s=()=>e(o).key,t=()=>e(o).color,c=()=>e(o).d;var d=wa();let w,k;C((I,B)=>{N(d,"d",c()),w=le(d,0,"svelte-1hx4dq3",null,w,I),k=Me(d,"",k,B)},[()=>({selected:s()===e(S)}),()=>({stroke:t()})]),_(n,d)});var G=p(O);{var X=n=>{var o=Ma(),s=D(o),t=p(s);H(t,17,()=>e(pe),K,(c,d)=>{let w=()=>e(d).key,k=()=>e(d).color;var I=Y(),B=D(I);{var V=x=>{var U=Pa();let Z;C((re,J,E)=>{N(U,"cx",re),N(U,"cy",J),Z=Me(U,"",Z,E)},[()=>e(W)(e(A).date),()=>e(te)(e(A)[w()]),()=>({fill:k()})]),_(x,U)};j(B,x=>{e(A)[w()]!==null&&x(V)})}_(c,I)}),C((c,d)=>{N(s,"x1",c),N(s,"x2",d),N(s,"y2",e(b))},[()=>e(W)(e(A).date),()=>e(W)(e(A).date)]),_(n,o)};j(G,n=>{e(A)&&n(X)})}f(ee),f(fe),C((n,o,s,t)=>{N(ue,"datetime",n),M(xe,o),N(ee,"viewBox",`0 0 ${e(i)??""} ${e(T)??""}`),N(ee,"aria-label",`Value of the three strategies and of the same money in the S&P 500 from ${s??""} to ${t??""}, on a logarithmic scale`)},[()=>e(F).date.toISOString().slice(0,10),()=>Pe(e(F).date),()=>Pe(e($)[0]),()=>Pe(e($)[1])]),la("pointerleave",ee,()=>Q(y,null)),ia(fe,"clientWidth",n=>Q(i,n)),_(a,ye),ve()}Ge(["pointermove"]);var Na=R('<td><span class="label svelte-1ggd9sd"> </span> </td>');function st(a,r){ce(r,!0);var l=Y(),h=D(l);H(h,17,()=>ya,K,(v,i)=>{const u=P(()=>r.fund.backtest_results?.[`${e(i)}_${r.metric}`]??null),q=P(()=>e(u)===null?"N/A":Ve[e(i)].format(e(u)));var T=Na();let b;var S=m(T),g=m(S,!0);f(S);var $=p(S);f(T),C(ne=>{b=le(T,1,`number ${e(i)??""}`,"svelte-1ggd9sd",b,ne),M(g,Ve[e(i)].label),M($,` ${e(q)??""}`)},[()=>({sorted:e(i)===r.sortedBy,loss:e(i).endsWith("return")&&ha(e(q))})]),_(v,T)}),_(a,l),ve()}function Ba(a,r){ce(r,!0);/**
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
 */let l=Re(r,["$$slots","$$events","$$legacy"]);const h=[["path",{d:"M12 5v14"}],["path",{d:"m19 12-7 7-7-7"}]];Ue(a,De({name:"arrow-down"},()=>l,{get iconNode(){return h},children:(v,i)=>{var u=Y(),q=D(u);Ne(q,()=>r.children??Be),_(v,u)},$$slots:{default:!0}})),ve()}function Ca(a,r){ce(r,!0);/**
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
 */let l=Re(r,["$$slots","$$events","$$legacy"]);const h=[["path",{d:"m5 12 7-7 7 7"}],["path",{d:"M12 19V5"}]];Ue(a,De({name:"arrow-up"},()=>l,{get iconNode(){return h},children:(v,i)=>{var u=Y(),q=D(u);Ne(q,()=>r.children??Be),_(v,u)},$$slots:{default:!0}})),ve()}var La=R('<p role="alert" class="svelte-1bqn7e4">The holdings could not be loaded.</p> <button class="button svelte-1bqn7e4" type="button">Retry</button>',1),Oa=R('<span class="svelte-1bqn7e4"><!><!>.</span>'),Ia=R("<th> </th>"),Ta=(a,r,l)=>r(l()),Va=R('<th><button type="button" class="svelte-1bqn7e4"> <!></button></th>'),Da=R('<td class="value svelte-1bqn7e4"><span class="full svelte-1bqn7e4"> </span> <span class="short svelte-1bqn7e4"> </span></td> <td class="shares svelte-1bqn7e4"> </td>',1),Ra=R('<tr class="svelte-1bqn7e4"><th scope="row" class="ticker svelte-1bqn7e4"> </th><td class="nameOfIssuer svelte-1bqn7e4"> </td><td class="allocation_percent svelte-1bqn7e4"><span class="bar svelte-1bqn7e4"></span> </td><!></tr>'),Ua=R("<td>&nbsp;</td>"),ja=R('<tr aria-hidden="true" class="svelte-1bqn7e4"></tr>'),za=R('<table><thead class="svelte-1bqn7e4"><tr class="svelte-1bqn7e4"></tr></thead><tbody class="svelte-1bqn7e4"></tbody></table>'),Fa=R("<a> </a>"),Ea=(a,r,l)=>Q(r,e(r)+l),Ha=R('<button class="button" type="button"> </button> <span class="muted svelte-1bqn7e4"> </span>',1),Ka=R('<p class="more svelte-1bqn7e4"><!></p>'),Wa=R('<p class="muted svelte-1bqn7e4"><!> <span class="svelte-1bqn7e4"><!></span></p> <!> <!>',1);function lt(a,r){ce(r,!0);let l=Xe(r,"compact",3,!1),h=se(void 0),v=se(!1);async function i(){Q(v,!1);try{Q(h,await ba(r.cik))}catch{Q(v,!0)}}ma(i);const u=P(()=>[{key:"ticker",label:"Ticker"},{key:"nameOfIssuer",label:"Company"},{key:"allocation_percent",label:"Share"},{key:"value",label:"Value"},{key:"shares",label:"Shares held"}].slice(0,l()?3:5)),q=500;let T=se(na(l()?6:100)),b=se("allocation_percent"),S=se(!1);const g=P(()=>[...e(h)??[]].sort((y,A)=>{const[z,F]=[y[e(b)],A[e(b)]];return(typeof z=="string"?z.localeCompare(F):z-F)*(e(S)?1:-1)})),$=P(()=>e(g).reduce((y,{value:A})=>y+A,0)),ne=P(()=>e(g).reduce((y,{allocation_percent:A})=>Math.max(y,A),0));function ge(y){Q(S,y===e(b)?!e(S):y==="ticker"||y==="nameOfIssuer",!0),Q(b,y,!0)}var ie=Y(),W=D(ie);{var te=y=>{var A=La(),z=p(D(A),2);z.__click=i,_(y,A)},pe=y=>{var A=Wa(),z=D(A),F=m(z);{var ye=L=>{var O=Oa(),G=m(O);{var X=t=>{var c=Se();C((d,w)=>M(c,`${d??""} in ${w??""} ${e(g).length===1?"position":"positions"}`),[()=>Ae(e($)),()=>e(g).length.toLocaleString("en-US")]),_(t,c)},n=t=>{var c=Se("No stocks or bonds");_(t,c)};j(G,t=>{e(g).length?t(X):t(n,!1)})}var o=p(G);{var s=t=>{var c=Se();C(d=>M(c,` on ${d??""}`),[()=>Pe(r.reported)]),_(t,c)};j(o,t=>{r.reported&&t(s)})}oa(),f(O),_(L,O)},de=L=>{var O=Se("Loading the holdings…");_(L,O)};j(F,L=>{e(h)?L(ye):L(de,!1)})}var _e=p(F,2),ue=m(_e);Ne(ue,()=>r.children??Be),f(_e),f(z);var xe=p(z,2);{var fe=L=>{var O=za();let G;var X=m(O),n=m(X);H(n,21,()=>e(u),K,(s,t)=>{let c=()=>e(t).key,d=()=>e(t).label;var w=Y(),k=D(w);{var I=V=>{var x=Ia(),U=m(x,!0);f(x),C(()=>{le(x,1,Le(c()),"svelte-1bqn7e4"),M(U,d())}),_(V,x)},B=V=>{var x=Va(),U=m(x);U.__click=[Ta,ge,c];var Z=m(U),re=p(Z);{var J=E=>{var oe=Y(),he=D(oe);{var Ce=ae=>{Ca(ae,{size:14})},qe=ae=>{Ba(ae,{size:14})};j(he,ae=>{e(S)?ae(Ce):ae(qe,!1)})}_(E,oe)};j(re,E=>{c()===e(b)&&E(J)})}f(U),f(x),C(()=>{le(x,1,Le(c()),"svelte-1bqn7e4"),N(x,"aria-sort",c()===e(b)?e(S)?"ascending":"descending":void 0),M(Z,`${d()??""} `)}),_(V,x)};j(k,V=>{l()?V(I):V(B,!1)})}_(s,w)}),f(n),f(X);var o=p(X);H(o,21,()=>e(g).slice(0,e(T)),K,(s,t)=>{var c=Ra(),d=m(c),w=m(d,!0);f(d);var k=p(d),I=m(k,!0);f(k);var B=p(k),V=m(B);let x;var U=p(V);f(B);var Z=p(B);{var re=J=>{var E=Da(),oe=D(E),he=m(oe),Ce=m(he);f(he);var qe=p(he,2),ae=m(qe,!0);f(qe),f(oe);var je=p(oe,2),Je=m(je,!0);f(je),C((Qe,Ye,$e)=>{M(Ce,`$${Qe??""}`),M(ae,Ye),M(Je,$e)},[()=>e(t).value.toLocaleString("en-US",{maximumFractionDigits:0}),()=>Ae(e(t).value),()=>e(t).shares.toLocaleString("en-US")]),_(J,E)};j(Z,J=>{l()||J(re)})}f(c),C((J,E)=>{M(w,e(t).ticker||"N/A"),M(I,e(t).nameOfIssuer),x=Me(V,"",x,J),M(U,` ${E??""}`)},[()=>({"--length":e(t).allocation_percent/e(ne)}),()=>we(e(t).allocation_percent/100,2)]),_(s,c)},s=>{var t=Y(),c=D(t);H(c,16,()=>Array(6),K,(d,w)=>{var k=ja();H(k,21,()=>e(u),K,(I,B)=>{let V=()=>e(B).key;var x=Ua();C(()=>le(x,1,Le(V()),"svelte-1bqn7e4")),_(I,x)}),f(k),_(d,k)}),_(s,t)}),f(o),f(O),C(s=>G=le(O,1,"svelte-1bqn7e4",null,G,s),[()=>({compact:l()})]),_(L,O)};j(xe,L=>{(!e(h)||e(g).length)&&L(fe)})}var ee=p(xe,2);{var ke=L=>{var O=Ka(),G=m(O);{var X=o=>{var s=Fa(),t=m(s);f(s),C(c=>{N(s,"href",`${ga??""}/funds/${r.cik??""}`),M(t,`All ${c??""} positions`)},[()=>e(g).length.toLocaleString("en-US")]),_(o,s)},n=o=>{var s=Ha(),t=D(s);t.__click=[Ea,T,q];var c=m(t);f(t);var d=p(t,2),w=m(d);f(d),C((k,I,B)=>{M(c,`Show ${k??""} more`),M(w,`${I??""} of ${B??""} positions shown`)},[()=>Math.min(q,e(g).length-e(T)),()=>e(T).toLocaleString("en-US"),()=>e(g).length.toLocaleString("en-US")]),_(o,s)};j(G,o=>{l()?o(X):o(n,!1)})}f(O),_(L,O)};j(ee,L=>{e(g).length>e(T)&&L(ke)})}_(y,A)};j(W,y=>{e(v)?y(te):y(pe,!1)})}_(a,ie),ve()}Ge(["click"]);export{Ba as A,rt as B,st as F,lt as H,tt as P,Ve as a,Ze as b,at as c,et as d,ya as f,pa as m};
