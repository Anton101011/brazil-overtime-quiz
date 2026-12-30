const fs=require('fs');const html=fs.readFileSync(process.argv[2]||'out5.html','utf8');
const scripts=[...html.matchAll(/<script(?: type="application\/json" id="data")?>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
let js=scripts[scripts.length-1].trim().slice(1,-1);const els={data:{textContent:scripts[0]}};
const chain=()=>new Proxy(function(){},{get:(t,k)=>k==='getLayers'?()=>[chain()]:k==='getLatLng'||k==='then'?undefined:chain(),apply:()=>chain()});
global.L=chain();global.localStorage={getItem:()=>null,setItem(){}};global.location={hash:''};global.innerWidth=1200;global.window={};global.print=()=>{};
const mkEl=()=>({setAttribute(){},classList:{add(){},remove(){}},textContent:'',innerHTML:'',hidden:false,value:'',focus(){},style:{}});
global.document={documentElement:{},head:{append(){}},addEventListener(){},querySelectorAll:()=>[],createElement:()=>({click(){}}),getElementById:i=>els[i]||(els[i]=mkEl())};
global.URL={createObjectURL:()=>''};global.Blob=class{};
js+=`
const at=(uf,office)=>{const i=QP.find(i=>D.o[i][8]===uf);return{oi:i,oc:D.o[i][0],pi:profFor(D.o[i],office),office}};
const T=(n,p,e)=>{const r=calc(p).a;console.log(Math.abs(r-e)<1e-6?'OK ':'BAD',n,r);if(Math.abs(r-e)>=1e-6)process.exitCode=1};
T('PE tier',Object.assign({type:'he50',sal:2200,div:220,ad:{k:'none'},days:[3,1.5,2.5,4],h:11},at('PE',false)),182.5);
T('ins 20%',Object.assign({type:'hora',sal:2000,div:220,ad:{k:'ins',g:20}},at('PE',false)),10.5645);
T('SC AR',Object.assign({type:'ar',days:[2,2.5,3,1]},at('SC',false)),66);
T('GO split',Object.assign({type:'split',sal:2200,div:220,ad:{k:'none'},h:20},at('GO',true)),150);
T('BA 100%',Object.assign({type:'he100',sal:3100,div:220,ad:{k:'ins',g:40},h:6},at('BA',false)),204.46);
T('MA tier',Object.assign({type:'he50',sal:2200,div:220,ad:{k:'none'},h:50},at('MA',false)),800);
T('combo',Object.assign({type:'combo',sal:2200,div:220,h:10,h2:0,end:1320,start:360,month:10,pause:60},at('BA',false)),254.35);
// expected pay: MA monthly tier 40h@50% then 100%; SP flat 50% + 100% sunday
const ma=at('MA',false),sp=at('SP',false);
const e1=expOf({sal:2200,div:220,h50:50,h100:0},D.prof[ma.pi]);console.log('exp MA',e1);if(Math.abs(e1-800)>1e-6)throw 'expMA';
const e2=expOf({sal:2200,h50:10,h100:4},D.prof[pf(sp.oi)]);console.log('exp SP',e2, D.prof[pf(sp.oi)].he, D.prof[pf(sp.oi)].hed);
const bad=s=>/undefined|NaN|\\[object|Infinity/.test(s);
const all=()=>els.charts.innerHTML+els.kpi.innerHTML+els.panel.innerHTML+els.filt.innerHTML+els['v-rev'].innerHTML+els['v-api'].innerHTML+els.hd.innerHTML;
function sweep(tag){for(const l of['zh','en','pt']){S.lang=l;S.mode='int';
 for(const tab of['dash','rev','uni','quiz','api']){S.tab=tab;render()}
 for(const mode of['int','geo'])for(const dim of Object.keys(W.D)){S.mode=mode;S.dim=dim;S.dv='all';S.reg='all';vDash();vRev();if(bad(all()))throw tag+' dash '+l+mode+dim}
 S.mode='int';S.dim='kind';S.reg='SPS';vDash();vRev();S.reg='all';
 for(const c of['kind','hs','hpp','cpk','ppp','vio','rat']){S.color=c;vDash();if(bad(all()))throw tag+' color '+c}
 S.sel=byCode['621131'];vDash();if(!els.panel.innerHTML.includes('RJ SJM')||bad(els.panel.innerHTML))throw 'panel';S.sel=null;
 S.q=gen('combo');submit(true);vQuiz();if(bad(els.qcard.innerHTML+els.qrule.innerHTML+els.qstats.innerHTML))throw 'quiz';vApi();if(bad(els['v-api'].innerHTML))throw 'api'}
 S.lang='zh';console.log(tag,'sweep ok')}
for(let i=0;i<100;i++)for(const ty of TYPES){const p=gen(ty);const x=calc(p).a;facts(p);qText(p);if(!isFinite(x)||x<0)throw ty}
sweep('nodata');
console.log('alerts (no data)',alerts(S.m).length,alerts(S.m).slice(0,4).map(a=>who(a)+' '+tr(W.RU[a.r])+' '+fv(a)).join(' | '));
// import: outlet CSV (v4 format) + staff CSV in pt headers
ingest(csvRows('网点编号;月份;在职人数;票量;加班小时;加班费;超2小时次数;未满11小时次数;吃饭不足次数\\n31101;11/2026;300;1.200.000;15000;250.000,50;30;10;0\\n99999999;2026-11;1;1;1;1;0;0;0\\n'));
let x=DB.O['2026-11']['31101'];console.log('outlet import',JSON.stringify(x),S.msg);if(x.vol!==1200000||x.heV!==250000.5||x.h!==15000)throw 'import';
let a=agg('2026-11')['31101'];console.log('outlet ratios',fn(a.hpp,1),fn(a.cpk),fn(a.hs,1));
const sx=at('MA',false).oc;
ingest(csvRows('matricula\\tnome\\tcodigo\\tcompetencia\\tsalario\\thoras_extras\\thoras_100\\tvalor_he\\tacima_2h\\tinterjornada\\tidade\\n'+'A1\\tAna\\t'+sx+'\\t2026-11\\t2.200,00\\t50\\t0\\t640,00\\t3\\t0\\t30\\n'+'A2\\t\\t'+sx+'\\t2026-11\\t2200\\t10\\t0\\t150\\t0\\t2\\t17\\n'));
const EE=DB.E['2026-11'];console.log('staff',EE.length,JSON.stringify(EE[0]),S.msg);
const AA=alerts(S.m).filter(z=>z.e);console.log('staff alerts',AA.map(z=>z.e.id+' '+z.r+' '+fn(z.v,1)+' lv'+z.lv).join(' | '));
const need=['A1 eUnd','A1 e2h','A1 eH','A2 e11','A2 eMin'];for(const n of need)if(!AA.some(z=>z.e.id+' '+z.r===n))throw 'missing '+n;
if(AA.some(z=>z.e.id==='A2'&&z.r==='eUnd'))throw 'A2 not underpaid (150 = 10h*10*1.5)';
// custom header mapping
st.cfg.map='hc=Funcionarios Ativos\\nvol=Objetos';AL=null;ingest(csvRows('codigo;mes;Funcionarios Ativos;Objetos\\n31101;2026-10;77;5000\\n'));if(DB.O['2026-10']['31101'].hc!==77)throw 'map';
// review status + export
const a0=alerts(S.m)[0];st.rv[rk(S.m,a0)]={s:2,n:'ok'};vRev();if(!els['v-rev'].innerHTML.includes('selected>'+tr(W.ss[2])))console.log('WARN status not shown');
DB={E:{},O:{}};reset();setMonths();
demo();const A=alerts(S.m);const by={};for(const z of A)by[z.r]=(by[z.r]||0)+1;console.log('demo month',MON[S.m],'alerts',A.length,'lv2',A.filter(z=>z.lv===2).length,JSON.stringify(by),'new',S.newN);
const T0=tot(S.m);console.log('demo tot hc',T0.hc,'hs',fn(T0.hs,1),'rat',fn(T0.rat,1),'dev',fn(T0.dev,2),'months',MON.length);
console.log('rep sample',A.filter(z=>rep(S.m,z)>0).length);
sweep('demo');
let t0=Date.now();reset();alerts(S.m);vDash();vRev();console.log('render ms',Date.now()-t0);
exportX().then(()=>console.log('export fallback ok'));
console.log('ALL_OK');`;
eval(js);
