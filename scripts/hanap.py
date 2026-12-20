# Run through build.py (exec), like feedback.py: uses head(), foot(), write().
# dunong.org/hanap/: one search across every Dunong site.
# The page loads /hanap/index.json (built daily by scripts/search_index.py) and searches it
# in the visitor's browser: no server, works on cheap phones, Tagalog and English, forgives typos.
# Every Dunong page links here from the 🔍 in the Dunong bar (see dunong_search.py in each site).

HANAP_CSS = """<style>
.hq{max-width:760px;margin:0 auto}
.hq form{display:flex;gap:8px;margin:0 0 10px}
.hq input{flex:1;min-width:0;font:inherit;font-size:18px;padding:13px 16px;border-radius:14px;border:2px solid var(--line);background:var(--card);color:var(--ink)}
.hq input:focus{outline:none;border-color:var(--tq)}
.hq form button{font:inherit;font-weight:700;font-size:16px;padding:0 18px;border-radius:14px;border:0;background:var(--deep);color:#fff;cursor:pointer}
.hq-meta{color:var(--soft);font-size:14.5px;min-height:22px;margin:0 2px 12px}
.hq-chips{display:flex;flex-wrap:wrap;gap:8px;margin:4px 0 22px}
.hq-chips button{font:inherit;font-size:14.5px;padding:7px 13px;border-radius:999px;border:1px solid var(--line);background:var(--tint);color:var(--ink);cursor:pointer}
.hq-chips button:hover{border-color:var(--tq)}
.hq-r{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.hq-r a{display:flex;gap:14px;align-items:flex-start;padding:14px 16px;border:1px solid var(--line);border-radius:14px;background:var(--card);text-decoration:none;color:inherit}
.hq-r a:hover,.hq-r a:focus-visible{border-color:var(--c,var(--tq));background:var(--tint);outline:none}
.hq-r img{width:40px;height:40px;border-radius:10px;flex:none;margin-top:2px}
.hq-r b{display:block;font-size:17.5px;line-height:1.3}
.hq-r small{display:block;font-size:13px;color:var(--soft);margin:3px 0 4px;font-weight:600}
.hq-r small i{font-style:normal;display:inline-block;padding:1px 8px;border-radius:999px;margin-left:6px;font-size:12px;background:var(--tint);border:1px solid var(--line)}
.hq-r span{display:block;font-size:15px;color:var(--soft);line-height:1.45}
.hq-r mark{background:rgba(64,224,208,.28);color:inherit;border-radius:3px;padding:0 1px}
.hq-more{display:block;margin:16px auto 0;font:inherit;font-weight:700;padding:10px 20px;border-radius:12px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer}
.hq-sites{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px;margin-top:8px}
.hq-sites a{display:flex;gap:10px;align-items:center;padding:10px 12px;border:1px solid var(--line);border-left:5px solid var(--c);border-radius:12px;text-decoration:none;color:inherit;font-weight:600;background:var(--card)}
.hq-sites img{width:32px;height:32px;border-radius:8px}
.hq-lang{text-align:right;font-size:14px;margin:4px 0 8px}.hq-more[hidden]{display:none}.hq-lang button{font:inherit;background:none;border:0;color:var(--acd);cursor:pointer;padding:2px 4px}
.hq-lang button[aria-pressed=true]{font-weight:700;text-decoration:underline}
.hq-empty{padding:18px;border:1px dashed var(--line);border-radius:14px;color:var(--soft)}
</style>"""

HANAP_JS = r"""<script>
(function(){
var T={tl:{ph:'Ano ang hinahanap mo? Hal. certificate, raffle, scam, presyo ng gas',go:'Hanapin',
 count:function(n,q){return n+' resulta para sa “'+q+'”'},none:function(q){return 'Walang nahanap para sa “'+q+'”. Subukan ang ibang salita, o tingnan ang lahat ng Dunong site sa ibaba.'},
 more:'Ipakita pa',try:'Subukan:',sites:'Lahat ng Dunong site',loading:'Inihahanda ang search…',err:'Hindi ma-load ang search. Subukang i-refresh ang page.',
 k:{home:'Home',tool:'Tool',guide:'Gabay',page:'Info'},h:'Hanapin sa buong Dunong'},
 en:{ph:'What are you looking for? e.g. certificate, raffle, scam, gas prices',go:'Search',
 count:function(n,q){return n+' result'+(n===1?'':'s')+' for “'+q+'”'},none:function(q){return 'Nothing found for “'+q+'”. Try other words, or see all Dunong sites below.'},
 more:'Show more',try:'Try:',sites:'All Dunong sites',loading:'Getting search ready…',err:'Search could not load. Try refreshing the page.',
 k:{home:'Home',tool:'Tool',guide:'Guide',page:'Info'},h:'Search all of Dunong'}};
var CHIPS={tl:['certificate','raffle','worship schedule','Bible games','scam sa GCash','presyo ng gas','13th month pay','pamasahe','burol at abuloy','reading practice'],
 en:['certificate','raffle','worship schedule','Bible games','GCash scam','gas prices','13th month pay','commute fare','wake page','reading practice']};
// Tagalog and English words that mean the same thing (each line is one group)
var SYN=['certificate sertipiko katibayan cert','schedule iskedyul skedyul takda lineup roster','raffle bunutan draw','song songs kanta awit awitin lyrics liriko chords tugtog hymn hymns',
 'game games laro play','read reading pagbasa basa bumasa','scam scams budol manloloko modus fraud','price prices presyo halaga magkano cost costs','gas gasolina krudo diesel fuel',
 'rice bigas','remittance padala','loan loans utang hiram pautang lending','salary sahod sweldo suweldo pay','wedding kasal','baptism binyag bautismo','wake burol lamay abuloy funeral libing',
 'fare pamasahe commute','documents papeles fees','kids bata children anak','church simbahan iglesia','slides presentation','sound tunog audio','quiz pagsusulit','news balita','good panalo',
 'id identification','form forms registration register','birthday kaarawan','greeting greetings pagbati','money pera ipon savings','business negosyo tindahan store','teacher guro','parent magulang','pastor pastors'];
var STOP={ang:1,ng:1,sa:1,na:1,mga:1,para:1,at:1,ay:1,ko:1,ako:1,mo:1,ka:1,ba:1,po:1,yung:1,ung:1,nang:1,the:1,a:1,an:1,of:1,for:1,to:1,and:1,in:1,on:1,my:1,how:1,paano:1,what:1,ano:1,is:1,ni:1,si:1,kay:1};
var syn={};SYN.forEach(function(l){var w=l.split(' ');w.forEach(function(x){syn[x]=w})});
function norm(s){return (s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9₱]+/g,' ').trim()}
function toks(s){return norm(s).split(' ').filter(Boolean)}
function lev(a,b,max){if(Math.abs(a.length-b.length)>max)return max+1;var p=[],i,j;for(j=0;j<=b.length;j++)p[j]=j;
 for(i=1;i<=a.length;i++){var c=[i],m=i;for(j=1;j<=b.length;j++){c[j]=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));
 if(i>1&&j>1&&a[i-1]===b[j-2]&&a[i-2]===b[j-1])c[j]=Math.min(c[j],p[j-2]+1);if(c[j]<m)m=c[j]}if(m>max)return max+1;p=c}return p[b.length]}
var url=new URL(location.href),L=url.searchParams.get('l')==='en'?'en':'tl';
try{if(!url.searchParams.get('l')&&localStorage.getItem('dunong-lang')==='en')L='en'}catch(e){}
var $=function(id){return document.getElementById(id)};
var inp=$('hq-in'),out=$('hq-r'),meta=$('hq-meta'),more=$('hq-more'),chips=$('hq-chips'),sites=$('hq-sites');
var DB=null,docs=[],shown=0,res=[];
function ui(){var t=T[L];document.documentElement.lang=L==='en'?'en':'fil';inp.placeholder=t.ph;$('hq-go').textContent=t.go;$('hq-h1').textContent=t.h;
 $('hq-try').textContent=t.try;$('hq-sites-h').textContent=t.sites;more.textContent=t.more;
 document.querySelectorAll('.hq-lang button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.l===L)});
 chips.innerHTML='';CHIPS[L].forEach(function(c){var b=document.createElement('button');b.type='button';b.textContent=c;b.onclick=function(){inp.value=c;run(true)};chips.appendChild(b)});
 if(DB)drawSites();run(false)}
document.querySelectorAll('.hq-lang button').forEach(function(b){b.onclick=function(){L=b.dataset.l;try{localStorage.setItem('dunong-lang',L==='en'?'en':'fil')}catch(e){}ui()}});
function drawSites(){sites.innerHTML='';Object.keys(DB.sites).forEach(function(k){if(k==='dunong')return;var s=DB.sites[k],a=document.createElement('a');
 a.href=s.u;a.style.setProperty('--c',s.c);a.innerHTML='<img src="'+s.i+'" alt="" width="32" height="32" loading="lazy"><span></span>';a.lastChild.textContent=s.n;sites.appendChild(a)})}
function prep(){docs=DB.docs.map(function(d){var path=decodeURIComponent(new URL(d[0]).pathname).replace(/[\/_.-]+/g,' ');
 return {u:d[0],t:d[1],d:d[2],h:d[3],s:d[4],k:d[5],l:d[6],
 f:[[lead(d[1]),12],[toks(d[1]),10],[toks(d[3]),7],[toks(path),6],[toks(d[2]),3],[toks(DB.sites[d[4]].n),2]],nt:norm(d[1]+' '+d[3])}})}
// the first words of a title name the page (Certificate Maker, Raffle Draw…), so they count most
function lead(t){return toks(t).filter(function(w){return w!=='free'&&w!=='libreng'&&w!=='libre'}).slice(0,3)}
function tokScore(q,list){var best=0;for(var i=0;i<list.length;i++){var w=list[i],s=0;
 if(w===q)s=1;else if(q.length>3&&(q===w+'s'||w===q+'s'))s=.95;else if(q.length>=3&&w.indexOf(q)===0)s=.8;else if(w.length>=4&&q.indexOf(w)===0)s=.55;
 else if(q.length>=5&&w.length>=4){var d=lev(q,w,q.length>=8?2:1);if(d<=(q.length>=8?2:1))s=.6}
 if(s>best){best=s;if(s===1)break}}return best}
function score(doc,qs,phrase){var total=0,hit=0;for(var i=0;i<qs.length;i++){var alts=qs[i],best=0;
 for(var a=0;a<alts.length;a++){var q=alts[a].w,m=alts[a].m;for(var f=0;f<doc.f.length;f++){var s=tokScore(q,doc.f[f][0])*doc.f[f][1]*m;if(s>best)best=s}}
 if(best>0){hit++;total+=best}}
 if(!hit)return 0;if(phrase&&doc.nt.indexOf(phrase)>=0)total+=6;
 total*=({home:1.5,tool:1.45,guide:1,page:.55})[doc.k]||1;
 if(doc.l!=='*'&&doc.l!==L)total*=.8;
 return {s:total,h:hit}}
function run(push){var raw=inp.value.trim(),t=T[L];more.hidden=true;
 if(push){var u=new URL(location.href);if(raw)u.searchParams.set('q',raw);else u.searchParams.delete('q');if(L==='en')u.searchParams.set('l','en');else u.searchParams.delete('l');history.replaceState(null,'',u)}
 if(!raw){out.innerHTML='';meta.textContent='';return}
 if(!DB){meta.textContent=t.loading;return}
 var words=toks(raw).filter(function(w){return !STOP[w]});if(!words.length)words=toks(raw);
 var qs=words.map(function(w){var a=[{w:w,m:1}];(syn[w]||[]).forEach(function(x){if(x!==w)a.push({w:x,m:.85})});return a});
 var phrase=norm(raw),all=[];
 docs.forEach(function(d){var r=score(d,qs,phrase);if(r)all.push({d:d,s:r.s,h:r.h})});
 var full=all.filter(function(r){return r.h===qs.length});
 res=(full.length?full:all.filter(function(r){return r.h>=Math.ceil(qs.length*.6)}));
 res.sort(function(a,b){return b.s-a.s});
 // one language per page pair: hide the other-language copy when both match
 var seen={};res=res.filter(function(r){var key=r.d.u.replace('/en/','/');if(seen[key])return false;seen[key]=1;return true});
 shown=0;out.innerHTML='';
 meta.textContent=res.length?t.count(res.length,raw):'';
 if(!res.length){out.innerHTML='<li class="hq-empty"></li>';out.firstChild.textContent=t.none(raw);return}
 draw(12,words)}
function hl(text,words){var el=document.createElement('span');var n=norm(text);var marks=[];
 words.forEach(function(w){if(w.length<3)return;var re=new RegExp('(^|[^a-z0-9])('+w.replace(/[^a-z0-9]/g,'')+')','g'),m;while((m=re.exec(n)))marks.push([m.index+m[1].length,m.index+m[1].length+w.length])});
 if(!marks.length||n.length!==text.length){el.textContent=text;return el}
 marks.sort(function(a,b){return a[0]-b[0]});var pos=0;marks.forEach(function(m){if(m[0]<pos)return;el.appendChild(document.createTextNode(text.slice(pos,m[0])));
 var k=document.createElement('mark');k.textContent=text.slice(m[0],m[1]);el.appendChild(k);pos=m[1]});el.appendChild(document.createTextNode(text.slice(pos)));return el}
function draw(n,words){var t=T[L];words=words||toks(inp.value);
 res.slice(shown,shown+n).forEach(function(r){var d=r.d,s=DB.sites[d.s],li=document.createElement('li'),a=document.createElement('a');
 a.href=d.u;a.style.setProperty('--c',s.c);var img=document.createElement('img');img.src=s.i;img.alt='';img.width=40;img.height=40;img.loading='lazy';
 var box=document.createElement('div'),b=document.createElement('b'),sm=document.createElement('small'),i=document.createElement('i');
 b.appendChild(hl(d.t,words));sm.textContent=s.n;i.textContent=t.k[d.k]||'';sm.appendChild(i);box.appendChild(b);box.appendChild(sm);
 if(d.d){var p=hl(d.d,words);box.appendChild(p)}a.appendChild(img);a.appendChild(box);li.appendChild(a);out.appendChild(li)});
 shown+=n;more.hidden=shown>=res.length}
more.onclick=function(){draw(20)};
$('hq-f').onsubmit=function(e){e.preventDefault();run(true);inp.blur()};
var tm;inp.oninput=function(){clearTimeout(tm);tm=setTimeout(function(){run(true)},180)};
inp.value=url.searchParams.get('q')||'';
ui();
fetch('/hanap/index.json').then(function(r){return r.json()}).then(function(j){DB=j;prep();drawSites();run(false)}).catch(function(){meta.textContent=T[L].err});
if(!inp.value)inp.focus();
})();
</script>"""


def hanap_page():
    h = head("Hanapin sa Dunong | Search Dunong",
             "Hanapin ang tamang Dunong tool o gabay: certificate, raffle, Bible games, presyo ng gas, scam guides at iba pa. Search every Dunong site at once.",
             "/hanap/")
    h = h.replace('<meta name="viewport"', '<meta name="robots" content="noindex,follow"><meta name="viewport"', 1)
    return h + HANAP_CSS + '''<section class="pghero"><div class="in"><p class="crumb"><a href="/">Dunong</a> › Hanap / Search</p>
<h1 id="hq-h1">Hanapin sa buong Dunong</h1></div></section>
<main><div class="wrap"><div class="hq">
<div class="hq-lang" role="group" aria-label="Wika / Language"><button type="button" data-l="tl">Tagalog</button> | <button type="button" data-l="en">English</button></div>
<form id="hq-f" role="search" action="/hanap/" method="get"><input id="hq-in" name="q" type="search" autocomplete="off" enterkeyhint="search" aria-label="Hanapin / Search"><button id="hq-go" type="submit">Hanapin</button></form>
<p class="hq-meta" id="hq-meta" aria-live="polite"></p>
<ol class="hq-r" id="hq-r"></ol>
<button class="hq-more" id="hq-more" type="button" hidden>Ipakita pa</button>
<p style="margin:26px 0 6px;font-weight:600" id="hq-try">Subukan:</p>
<div class="hq-chips" id="hq-chips"></div>
<h2 id="hq-sites-h" style="font-size:20px">Lahat ng Dunong site</h2>
<div class="hq-sites" id="hq-sites"></div>
</div></div></main>
''' + HANAP_JS + foot()


write("/hanap/", hanap_page())
