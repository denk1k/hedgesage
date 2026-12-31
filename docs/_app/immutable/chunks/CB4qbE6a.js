import{aJ as Fe,ai as fe,aa as Ye,a2 as $e,ao as He,R as Ke,a_ as ea,aM as aa,aK as ta,ap as De,p as ne,k as X,a as T,o as we,q as Me,b as u,c as oe,e as We,f as V,d as f,s as y,r as v,t as N,g as e,u as C,i as se,ac as me,ab as sa,j as J,aw as ra,n as la,l as je}from"./shxqFNk3.js";import"./DsnmJJEf.js";import{s as Re,r as Te,p as Ge,i as F}from"./DIysBmSk.js";import{I as Ve,h as ke,n as ze,e as H,j as be,i as K,c as qe,g as na,o as oa}from"./CITOOpJa.js";import{s as A,o as ca}from"./Blqm7ik2.js";import{a as re,b as Se,s as L,d as Be}from"./B213QjT_.js";import{m as ia,c as va,b as da,u as _a,d as ua,a as fa,n as ha}from"./Cnjv6xif.js";import{b as ba}from"./BMz53y4q.js";function Qa(t,a,s=a){var n=new WeakSet;Fe(t,"input",async o=>{var c=o?t.defaultValue:t.value;if(c=Ce(t)?Ne(c):c,s(c),fe!==null&&n.add(fe),await Ye(),c!==(c=a())){var i=t.selectionStart,M=t.selectionEnd;t.value=c??"",M!==null&&(t.selectionStart=i,t.selectionEnd=Math.min(M,t.value.length))}}),(Ke&&t.defaultValue!==t.value||$e(a)==null&&t.value)&&(s(Ce(t)?Ne(t.value):t.value),fe!==null&&n.add(fe)),He(()=>{var o=a();if(t===document.activeElement){var c=ea??fe;if(n.has(c))return}Ce(t)&&o===Ne(t.value)||t.type==="date"&&!o&&!t.value||o!==t.value&&(t.value=o??"")})}const Le=new Set;function Ya(t,a,s,n,o=n){var c=s.getAttribute("type")==="checkbox",i=t;let M=!1;if(a!==null)for(var O of a)i=i[O]??=[];i.push(s),Fe(s,"change",()=>{var d=s.__value;c&&(d=Ee(i,d,s.checked)),o(d)},()=>o(c?[]:null)),He(()=>{var d=n();if(Ke&&s.defaultChecked!==s.checked){M=!0;return}c?(d=d||[],s.checked=d.includes(s.__value)):s.checked=aa(s.__value,d)}),ta(()=>{var d=i.indexOf(s);d!==-1&&i.splice(d,1)}),Le.has(i)||(Le.add(i),De(()=>{i.sort((d,I)=>d.compareDocumentPosition(I)===4?-1:1),Le.delete(i)})),De(()=>{if(M){var d;if(c)d=Ee(i,d,s.checked);else{var I=i.find(R=>R.checked);d=I?.__value}o(d)}})}function Ee(t,a,s){for(var n=new Set,o=0;o<t.length;o+=1)t[o].checked&&n.add(t[o].__value);return s||n.delete(a),Array.from(n)}function Ce(t){var a=t.type;return a==="number"||a==="range"}function Ne(t){return t===""?null:+t}function ma(t,a){ne(a,!0);/**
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
 */let s=Te(a,["$$slots","$$events","$$legacy"]);const n=[["path",{d:"M12 5v14"}],["path",{d:"m19 12-7 7-7-7"}]];Ve(t,Re({name:"arrow-down"},()=>s,{get iconNode(){return n},children:(o,c)=>{var i=X(),M=T(i);we(M,()=>a.children??Me),u(o,i)},$$slots:{default:!0}})),oe()}const he={copy:{label:"Copied",rebalances:"Rebalances on filing dates",explanation:"Buys the fund’s reported holdings on the day each filing is published, up to 45 days after the quarter ends. Bonds and anything else without a price stay in cash.",color:"var(--series-copy)"},copy_scaled:{label:"Copied (Scaled)",rebalances:"Rebalances on filing dates, scaled to 100%",explanation:"Like “Copied”, but scaled up so that the holdings with a price add up to 100% of the portfolio.",color:"var(--series-copy-scaled)"},fund:{label:"Original",rebalances:"Rebalances at the end of the quarter",explanation:"Buys the reported holdings on the last day of the quarter, before anyone could copy them. This is not the fund’s own return: filings leave out shorts, options, foreign stocks, cash and fees.",color:"var(--series-fund)"}},Oe=Object.keys(he),Ie={total_return:{label:"Total",format:t=>ke(t,0,"exceptZero")},annualized_return:{label:"Per year",format:t=>ke(t)},sharpe_ratio:{label:"Sharpe",format:ze},calmar_ratio:{label:"Calmar",format:ze},max_drawdown:{label:"Deepest fall",format:t=>ke(t)}},ga=Object.keys(Ie);function $a(t,a){ne(a,!0);/**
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
 */let s=Te(a,["$$slots","$$events","$$legacy"]);const n=[["path",{d:"M5 12h14"}],["path",{d:"M12 5v14"}]];Ve(t,Re({name:"plus"},()=>s,{get iconNode(){return n},children:(o,c)=>{var i=X(),M=T(i);we(M,()=>a.children??Me),u(o,i)},$$slots:{default:!0}})),oe()}function ya(t,a,s,n,o){const c=t.currentTarget.getBoundingClientRect();J(a,ha(s.points,e(n).invert((t.clientX-c.left)/c.width*e(o))))}var pa=V('<span><span class="key"></span> <b> </b></span>'),xa=me('<line></line><text dy="0.32em" text-anchor="end"> </text>',1),ka=me('<text text-anchor="middle"> </text>'),qa=me("<path></path>"),Sa=me('<circle r="4.5"></circle>'),wa=me('<line class="hovered" y1="0"></line><!>',1),Ma=V('<div class="readout"><!> <time class="muted"> </time></div> <div><svg class="chart" role="img"><!><!><!><!></svg></div>',1);function et(t,a){ne(a,!0);let s=Ge(a,"tall",3,!1),n=se(1e3);const o=52,c=6,i=C(()=>s()&&e(n)>640?400:300),M=C(()=>e(i)-28),O=C(()=>[a.points[0].date,a.points[a.points.length-1].date]),d=C(()=>a.points.flatMap(h=>Oe.map(_=>h[`PortfolioValue_${_}`])).filter(h=>h!==null)),I=C(()=>Math.min(...e(d))),R=C(()=>Math.max(...e(d))),z=C(()=>_a(e(O),[o,e(n)-c])),W=C(()=>ua([e(I),e(R)],[e(M)-8,8])),ce=C(()=>[...Oe.filter(h=>h!==a.selected),a.selected].map(h=>{const _=`PortfolioValue_${h}`;return{metric:h,key:_,d:fa(b=>e(z)(b.date),b=>e(W)(b[_])).defined(b=>b[_]!==null)(a.points)}}));let j=se(null);const Pe=C(()=>a.points.findLast(h=>e(ce).every(({key:_})=>h[_]!==null))??a.points[a.points.length-1]),ie=C(()=>e(j)??e(Pe));var ge=Ma(),w=T(ge),U=f(w);H(U,17,()=>Oe,K,(h,_)=>{const b=C(()=>e(ie)[`PortfolioValue_${e(_)}`]);var P=pa();let r;var l=f(P);let g;var p=y(l),B=y(p),m=f(B,!0);v(B),v(P),N((x,k,q)=>{r=re(P,1,"",null,r,x),g=Se(l,"",g,k),A(p,` ${he[e(_)].label??""} `),A(m,q)},[()=>({muted:e(_)!==a.selected}),()=>({background:he[e(_)].color}),()=>e(b)===null?"N/A":be(e(b))]),u(h,P)});var D=y(U,2),ee=f(D,!0);v(D),v(w);var ve=y(w,2),Z=f(ve);Z.__pointermove=[ya,j,a,z,n];var de=f(Z);H(de,17,()=>ia(e(I),e(R)),K,(h,_)=>{var b=xa(),P=T(b);L(P,"x1",o);var r=y(P);L(r,"x",o-8);var l=f(r,!0);v(r),N((g,p,B,m)=>{L(P,"x2",e(n)-c),L(P,"y1",g),L(P,"y2",p),L(r,"y",B),A(l,m)},[()=>e(W)(e(_)),()=>e(W)(e(_)),()=>e(W)(e(_)),()=>be(e(_))]),u(h,b)});var ye=y(de);H(ye,17,()=>e(z).ticks(e(n)<640?4:8),K,(h,_)=>{var b=ka(),P=f(b,!0);v(b),N((r,l)=>{L(b,"x",r),L(b,"y",e(i)-6),A(P,l)},[()=>e(z)(e(_)),()=>va(e(_),e(O))]),u(h,b)});var ae=y(ye);H(ae,17,()=>e(ce),K,(h,_)=>{let b=()=>e(_).metric,P=()=>e(_).d;var r=qa();let l,g;N((p,B)=>{L(r,"d",P()),l=re(r,0,"svelte-1hx4dq3",null,l,p),g=Se(r,"",g,B)},[()=>({selected:b()===a.selected}),()=>({stroke:he[b()].color})]),u(h,r)});var pe=y(ae);{var _e=h=>{var _=wa(),b=T(_),P=y(b);H(P,17,()=>e(ce),K,(r,l)=>{let g=()=>e(l).metric,p=()=>e(l).key;var B=X(),m=T(B);{var x=k=>{var q=Sa();let S;N((E,Q,te)=>{L(q,"cx",E),L(q,"cy",Q),S=Se(q,"",S,te)},[()=>e(z)(e(j).date),()=>e(W)(e(j)[p()]),()=>({fill:he[g()].color})]),u(k,q)};F(m,k=>{e(j)[p()]!==null&&k(x)})}u(r,B)}),N((r,l)=>{L(b,"x1",r),L(b,"x2",l),L(b,"y2",e(M))},[()=>e(z)(e(j).date),()=>e(z)(e(j).date)]),u(h,_)};F(pe,h=>{e(j)&&h(_e)})}v(Z),v(ve),N((h,_,b,P,r)=>{L(D,"datetime",h),A(ee,_),L(Z,"viewBox",`0 0 ${e(n)??""} ${e(i)??""}`),L(Z,"aria-label",`Growth of ${b??""} from ${P??""} to ${r??""}, on a logarithmic scale`)},[()=>e(ie).date.toISOString().slice(0,10),()=>qe(e(ie).date),()=>be(1e6),()=>qe(e(O)[0]),()=>qe(e(O)[1])]),sa("pointerleave",Z,()=>J(j,null)),da(ve,"clientWidth",h=>J(n,h)),u(t,ge),oe()}We(["pointermove"]);var Pa=V('<td><span class="label svelte-1ggd9sd"> </span> </td>');function at(t,a){ne(a,!0);var s=X(),n=T(s);H(n,17,()=>ga,K,(o,c)=>{const i=C(()=>a.fund.backtest_results?.[`${e(c)}_${a.metric}`]??null),M=C(()=>e(i)===null?"N/A":Ie[e(c)].format(e(i)));var O=Pa();let d;var I=f(O),R=f(I,!0);v(I);var z=y(I);v(O),N(W=>{d=re(O,1,`number ${e(c)??""}`,"svelte-1ggd9sd",d,W),A(R,Ie[e(c)].label),A(z,` ${e(M)??""}`)},[()=>({sorted:e(c)===a.sortedBy,loss:e(c).endsWith("return")&&na(e(M))})]),u(o,O)}),u(t,s),oe()}function Aa(t,a){ne(a,!0);/**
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
 */let s=Te(a,["$$slots","$$events","$$legacy"]);const n=[["path",{d:"m5 12 7-7 7 7"}],["path",{d:"M12 19V5"}]];Ve(t,Re({name:"arrow-up"},()=>s,{get iconNode(){return n},children:(o,c)=>{var i=X(),M=T(i);we(M,()=>a.children??Me),u(o,i)},$$slots:{default:!0}})),oe()}var Ba=V('<p role="alert" class="svelte-1bqn7e4">The holdings could not be loaded.</p> <button class="button svelte-1bqn7e4" type="button">Retry</button>',1),La=V('<span class="svelte-1bqn7e4"> <!>.</span>'),Ca=V("<th> </th>"),Na=(t,a,s)=>a(s()),Oa=V('<th><button type="button" class="svelte-1bqn7e4"> <!></button></th>'),Ia=V('<td class="value svelte-1bqn7e4"><span class="full svelte-1bqn7e4"> </span> <span class="short svelte-1bqn7e4"> </span></td> <td class="shares svelte-1bqn7e4"> </td>',1),Ra=V('<tr class="svelte-1bqn7e4"><th scope="row" class="ticker svelte-1bqn7e4"> </th><td class="nameOfIssuer svelte-1bqn7e4"> </td><td class="allocation_percent svelte-1bqn7e4"><span class="bar svelte-1bqn7e4"></span> </td><!></tr>'),Ta=V("<td>&nbsp;</td>"),Va=V('<tr aria-hidden="true" class="svelte-1bqn7e4"></tr>'),Ua=V("<a> </a>"),Da=(t,a,s)=>J(a,e(a)+s),ja=V('<button class="button" type="button"> </button> <span class="muted svelte-1bqn7e4"> </span>',1),za=V('<p class="more svelte-1bqn7e4"><!></p>'),Ea=V('<p class="muted svelte-1bqn7e4"><!> <span class="svelte-1bqn7e4"><!></span></p> <table><thead class="svelte-1bqn7e4"><tr class="svelte-1bqn7e4"></tr></thead><tbody class="svelte-1bqn7e4"></tbody></table> <!>',1);function tt(t,a){ne(a,!0);let s=Ge(a,"compact",3,!1),n=se(void 0),o=se(!1);async function c(){J(o,!1);try{J(n,await oa(a.cik))}catch{J(o,!0)}}ca(c);const i=C(()=>[{key:"ticker",label:"Ticker"},{key:"nameOfIssuer",label:"Company"},{key:"allocation_percent",label:"Share"},{key:"value",label:"Value"},{key:"shares",label:"Shares held"}].slice(0,s()?3:5)),M=500;let O=se(ra(s()?6:100)),d=se("allocation_percent"),I=se(!1);const R=C(()=>[...e(n)??[]].sort((w,U)=>{const[D,ee]=[w[e(d)],U[e(d)]];return(typeof D=="string"?D.localeCompare(ee):D-ee)*(e(I)?1:-1)})),z=C(()=>e(R).reduce((w,{value:U})=>w+U,0)),W=C(()=>e(R).reduce((w,{allocation_percent:U})=>Math.max(w,U),0));function ce(w){J(I,w===e(d)?!e(I):w==="ticker"||w==="nameOfIssuer",!0),J(d,w,!0)}var j=X(),Pe=T(j);{var ie=w=>{var U=Ba(),D=y(T(U),2);D.__click=c,u(w,U)},ge=w=>{var U=Ea(),D=T(U),ee=f(D);{var ve=r=>{var l=La(),g=f(l),p=y(g);{var B=m=>{var x=je();N(k=>A(x,` on ${k??""}`),[()=>qe(a.reported)]),u(m,x)};F(p,m=>{a.reported&&m(B)})}la(),v(l),N((m,x)=>A(g,`${m??""} in ${x??""}
                ${e(R).length===1?"position":"positions"}`),[()=>be(e(z)),()=>e(R).length.toLocaleString("en-US")]),u(r,l)},Z=r=>{var l=je("Loading the holdings…");u(r,l)};F(ee,r=>{e(n)?r(ve):r(Z,!1)})}var de=y(ee,2),ye=f(de);we(ye,()=>a.children??Me),v(de),v(D);var ae=y(D,2);let pe;var _e=f(ae),h=f(_e);H(h,21,()=>e(i),K,(r,l)=>{let g=()=>e(l).key,p=()=>e(l).label;var B=X(),m=T(B);{var x=q=>{var S=Ca(),E=f(S,!0);v(S),N(()=>{re(S,1,Be(g()),"svelte-1bqn7e4"),A(E,p())}),u(q,S)},k=q=>{var S=Oa(),E=f(S);E.__click=[Na,ce,g];var Q=f(E),te=y(Q);{var G=Y=>{var le=X(),ue=T(le);{var Ae=$=>{Aa($,{size:14})},xe=$=>{ma($,{size:14})};F(ue,$=>{e(I)?$(Ae):$(xe,!1)})}u(Y,le)};F(te,Y=>{g()===e(d)&&Y(G)})}v(E),v(S),N(()=>{re(S,1,Be(g()),"svelte-1bqn7e4"),L(S,"aria-sort",g()===e(d)?e(I)?"ascending":"descending":void 0),A(Q,`${p()??""} `)}),u(q,S)};F(m,q=>{s()?q(x):q(k,!1)})}u(r,B)}),v(h),v(_e);var _=y(_e);H(_,21,()=>e(R).slice(0,e(O)),K,(r,l)=>{var g=Ra(),p=f(g),B=f(p,!0);v(p);var m=y(p),x=f(m,!0);v(m);var k=y(m),q=f(k);let S;var E=y(q);v(k);var Q=y(k);{var te=G=>{var Y=Ia(),le=T(Y),ue=f(le),Ae=f(ue);v(ue);var xe=y(ue,2),$=f(xe,!0);v(xe),v(le);var Ue=y(le,2),Je=f(Ue,!0);v(Ue),N((Xe,Ze,Qe)=>{A(Ae,`$${Xe??""}`),A($,Ze),A(Je,Qe)},[()=>e(l).value.toLocaleString("en-US",{maximumFractionDigits:0}),()=>be(e(l).value),()=>e(l).shares.toLocaleString("en-US")]),u(G,Y)};F(Q,G=>{s()||G(te)})}v(g),N((G,Y)=>{A(B,e(l).ticker||"N/A"),A(x,e(l).nameOfIssuer),S=Se(q,"",S,G),A(E,` ${Y??""}`)},[()=>({"--length":e(l).allocation_percent/e(W)}),()=>ke(e(l).allocation_percent/100,2)]),u(r,g)},r=>{var l=X(),g=T(l);H(g,17,()=>e(n)?[]:Array(6),K,(p,B)=>{var m=Va();H(m,21,()=>e(i),K,(x,k)=>{let q=()=>e(k).key;var S=Ta();N(()=>re(S,1,Be(q()),"svelte-1bqn7e4")),u(x,S)}),v(m),u(p,m)}),u(r,l)}),v(_),v(ae);var b=y(ae,2);{var P=r=>{var l=za(),g=f(l);{var p=m=>{var x=Ua(),k=f(x);v(x),N(q=>{L(x,"href",`${ba??""}/funds/${a.cik??""}`),A(k,`All ${q??""} positions`)},[()=>e(R).length.toLocaleString("en-US")]),u(m,x)},B=m=>{var x=ja(),k=T(x);k.__click=[Da,O,M];var q=f(k);v(k);var S=y(k,2),E=f(S);v(S),N((Q,te,G)=>{A(q,`Show ${Q??""} more`),A(E,`${te??""} of ${G??""} positions shown`)},[()=>Math.min(M,e(R).length-e(O)),()=>e(O).toLocaleString("en-US"),()=>e(R).length.toLocaleString("en-US")]),u(m,x)};F(g,m=>{s()?m(p):m(B,!1)})}v(l),u(r,l)};F(b,r=>{e(R).length>e(O)&&r(P)})}N(r=>pe=re(ae,1,"svelte-1bqn7e4",null,pe,r),[()=>({compact:s()})]),u(w,U)};F(Pe,w=>{e(o)?w(ie):w(ge,!1)})}u(t,j),oe()}We(["click"]);export{ma as A,et as B,at as F,tt as H,$a as P,ga as a,Ya as b,Oe as c,Qa as d,Ie as f,he as m};
