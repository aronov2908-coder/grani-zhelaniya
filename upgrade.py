from pathlib import Path
import json
p=Path("project/app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
catalog=json.loads(Path("catalog.json").read_text(encoding="utf-8"))
# Bundle the same stories as the online catalog, with safe script escaping.
start=s.index("const bundled=")+len("const bundled=")
end=s.index(";\nconst KEY=",start)
s=s[:start]+json.dumps(catalog,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")+s[end:]
s=s.replace("</style>", """
:root{--bg:#181221;--panel:#2b2034;--ink:#fff5ee;--pink:#e6a8bb;--gold:#e8c29b}
body{background:radial-gradient(ellipse at 80% 0%,#54364f 0,transparent 48%),linear-gradient(180deg,#211729,#130e1a)}
header{border-bottom:1px solid #dcb0a644;background:#24192bea}
.brand{font-size:23px;letter-spacing:.02em}
.hero{padding:10px 0 20px}
.cards{grid-template-columns:repeat(2,minmax(0,1fr));gap:13px}
.card{border-radius:16px;border-color:#c49c9255;box-shadow:0 10px 28px #08060d88}
.card .art{height:clamp(170px,42vw,340px)}
.scene .art{height:clamp(230px,49vh,520px)}
.card .pad{padding:13px}
.card h2{font-size:clamp(19px,4.7vw,28px)}
.card .pad p{font-size:13px}
.card .artlabel{font-size:clamp(18px,4vw,25px)}
.primary{background:linear-gradient(120deg,#ad627d,#754975)!important}
.nav{gap:4px;padding-inline:5px}
.nav button{font-size:11px;padding:10px 3px;border-radius:10px}
.art.forest{background:radial-gradient(ellipse at 70% 22%,#b4d7bf 0 5%,transparent 16%),linear-gradient(160deg,#102c29,#467260 53%,#0d191b)}
.art.forest:before{background:#183c34;inset:15% -8% 0;clip-path:polygon(0 100%,0 0,8% 0,12% 100%,19% 100%,20% 5%,26% 5%,28% 100%,42% 100%,45% 0,51% 0,53% 100%,63% 100%,65% 12%,71% 12%,75% 100%,87% 100%,89% 0,96% 0,100% 100%)}
.art.forest:after{background:#13251e;opacity:.7;inset:30% -12% 0;clip-path:polygon(0 100%,0 15%,9% 9%,12% 100%,28% 100%,30% 0,36% 0,39% 100%,67% 100%,69% 0,76% 0,78% 100%,92% 100%,95% 0,100% 0,100% 100%)}
.art img{animation:cinema 22s ease-in-out infinite alternate}
@keyframes cinema{from{transform:scale(1)}to{transform:scale(1.055)}}
.profilehead{display:flex;align-items:center;gap:14px;padding:18px;border:1px solid #d6a0ad55;border-radius:18px;background:linear-gradient(125deg,#4c3047,#251b31)}
.avatar{width:64px;height:64px;display:grid;place-items:center;font-size:30px;border-radius:50%;border:1px solid #e6bca0;background:#58384f}
.ach{display:flex;gap:12px;align-items:center;padding:14px 0;border-bottom:1px solid #a87a9a33}
.achicon{font-size:23px;width:42px;text-align:center}
.ach.locked{opacity:.5}
@media(min-width:700px){.cards{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:350px){.cards{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){.art img{animation:none}}
</style>""",1)
s=s.replace("(s.theme==='rain'?'rain':'moon')","(s.theme==='forest'?'forest':s.theme==='rain'?'rain':'moon')")
s=s.replace("['home','◈ Истории'],['saves','▤ Сохранения'],['gallery','♡ Галерея'],['settings','⚙ Онлайн']","['home','◈ Истории'],['saves','▤ Слоты'],['gallery','♡ Галерея'],['profile','♙ Профиль'],['settings','⚙ Онлайн']")
s=s.replace("else if(screen==='stats')stats()","else if(screen==='stats')stats();else if(screen==='profile')profile()")
s=s.replace("for(let s of getStories()){let card=", "for(let s of getStories().sort((a,b)=>Number(['moon-garden','rain-station'].includes(a.id))-Number(['moon-garden','rain-station'].includes(b.id)))){let card=")
s=s.replace("el('p',s.description,'muted'),el('p',`${Object.keys(s.nodes).length} сцен с ответвлениями`,'small')","el('p',s.description,'muted'),el('p','Сезон 1 · Глава 1 · '+Object.keys(s.nodes).length+' сцен','small')")
s=s.replace("db.last=key();if(!persist())", "db.last=key();if(st.done){db.finished=db.finished||{};let n=active.nodes[st.node];if(n?.end)db.finished[active.id+':'+n.end]={story:active.id,end:n.end};}if(!persist())")
insert="""
function profile(){
 title('Мой профиль','Грани желания');
 let prof=db.profile||{name:'Читатель',icon:'✧'},p=el('div','','profilehead'),av=el('div',prof.icon,'avatar'),names=el('div');
 add(names,el('h2',prof.name),el('p','Личный профиль · сохранён на устройстве','muted'));
 add(p,av,names);main.append(p);
 let panel=el('div','','panel'),i=el('input');i.className='field';i.maxLength=32;i.value=prof.name;i.placeholder='Имя игрока';
 let sel=el('select');sel.className='field';for(let icon of ['✧','☾','❀','♛','♡','♠']){let o=el('option',icon);o.value=icon;sel.append(o)}sel.value=prof.icon;
 add(panel,el('h3','Настроить профиль'),i,el('p','Аватар','muted'),sel,el('p',''),btn('Сохранить',()=>{db.profile={name:i.value.trim().slice(0,32)||'Читатель',icon:sel.value};persist();render()},'primary full'));main.append(panel);
 let saves=Object.values(db.saves),read=saves.reduce((a,x)=>a+(x.state.seen?.length||0),0),choices=saves.reduce((a,x)=>a+(x.state.history||[]).filter(h=>h.choice).length,0),ends=new Set([...Object.values(db.finished||{}).map(x=>x.story+':'+x.end),...saves.filter(x=>x.state.done).map(x=>x.story+':'+(getStories().find(s=>s.id===x.story)?.nodes[x.state.node]?.end||'финал'))]),romance=Object.keys(db.unlocked).length,stories=new Set(saves.map(x=>x.story)).size;
 let list=[['✧','Первый шаг','Начать любую историю',saves.length>0],['◈','Любопытство','Прочитать 25 сцен',read>=25],['⚖','Своя судьба','Принять 10 решений',choices>=10],['♡','Сердце открыто','Открыть романтический момент',romance>=1],['♛','До рассвета','Дойти до любой концовки',ends.size>=1],['☾','Многоликий финал','Открыть 3 разные концовки',ends.size>=3],['❀','Коллекционер','Начать 2 разные истории',stories>=2]];
 main.append(el('h2','Достижения · '+list.filter(x=>x[3]).length+'/'+list.length));
 let a=el('div','','panel');for(let [icon,name,desc,ok] of list){let r=el('div','','ach'+(ok?'':' locked')),d=el('div');add(d,el('b',name),el('p',desc,'muted small'));add(r,el('div',icon,'achicon'),d,el('span',ok?'✓':'🔒','muted'));a.append(r)}main.append(a);
 main.append(el('p',read+' сцен · '+choices+' решений · '+ends.size+' финалов','muted'));
}
"""
s=s.replace("window.nativeBack=",insert+"\nwindow.nativeBack=",1)
p.write_text(s,encoding="utf-8")
g=Path("project/app/build.gradle");v=g.read_text();g.write_text(v.replace("versionCode 1; versionName '0.1.0'","versionCode 2; versionName '0.2.0'"))

# Forest art is an optional bundle until the user uploads it.
import zipfile
art=Path("forest-art.zip")
if art.exists():
    with zipfile.ZipFile(art) as z:
        for name in z.namelist():
            if name in {f"forest/{i:02}.jpg" for i in range(16)}:
                dest=Path("project/app/src/main/assets")/name
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(z.read(name))
    assert all(Path(f"project/app/src/main/assets/forest/{i:02}.jpg").exists() for i in range(16))
# Serve the bundled JPEGs through the existing safe HTTPS asset origin.
java=Path("project/app/src/main/java/ru/grani/zhelaniya/MainActivity.java")
j=java.read_text(encoding="utf-8")
needle='Uri u=r.getUrl(); if(HOST.equals(u.getHost())'
replacement='Uri u=r.getUrl(); if(HOST.equals(u.getHost()) && u.getPath()!=null && u.getPath().matches("/forest/[0-9]{2}\\\\.jpg")) { try { return new WebResourceResponse("image/jpeg",null,getAssets().open(u.getPath().substring(1))); } catch(IOException e){ return null; } } if(HOST.equals(u.getHost())'
assert needle in j
java.write_text(j.replace(needle,replacement,1),encoding="utf-8")
# Keep newer bundled revisions over stale downloads, while retaining save-compatible version IDs.
s=p.read_text(encoding="utf-8")
s=s.replace("for(let s of db.catalog?.stories||[])m.set(s.id,s)","for(let s of db.catalog?.stories||[]){let old=m.get(s.id);if(!old||(s.revision||0)>=(old.revision||0))m.set(s.id,s)}")
s=s.replace("card.append(art(active,n.place,n.image))","card.append(art(active,n.place,n.imagesByPlayer?.[st.stats['Алина']>=1?'Алина':'Максим']||n.image))")
s=s.replace("let i=el('img');i.src=u.href;i.alt='';","let i=el('img');i.src=u.href;i.alt=label;i.decoding='async';")
s=s.replace("</style>", """
.scene .art{height:clamp(280px,57vh,640px)}
.art img{object-fit:cover;object-position:center}
.scene .art img{animation:forestCinematic 15s ease-in-out infinite alternate}
@keyframes forestCinematic{from{transform:scale(1)}to{transform:scale(1.055) translateY(-0.7%)}}
@media(prefers-reduced-motion:reduce){.scene .art img{animation:none}}
</style>""",1)
p.write_text(s,encoding="utf-8")
g=Path("project/app/build.gradle");v=g.read_text();g.write_text(v.replace("versionCode 2; versionName '0.2.0'","versionCode 3; versionName '0.3.0'"))
