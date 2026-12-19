// Run with Node 18+ after editing the shared templates or content. No packages required.
import {writeFileSync} from 'node:fs';
import {site, approach, topics, programs, opportunities, concepts, innovations, guides, photos} from './content.mjs';
const org='Nepal Center for Agricultural Innovation and Climate Resilience';
const phone='tel:+977'+site.phone;
const address='Itahari–05, Sunsari, Koshi Province, Nepal';
const locationLink='https://www.google.com/maps/search/?api=1&amp;query=Itahari+Ward+5+Sunsari+Nepal';
const e=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const paths={
  arrow:'M3 12h18m-7-7 7 7-7 7', up:'M5 19 19 5M6 5h13v13', down:'m6 9 6 6 6-6', next:'m9 6 6 6-6 6',
  pause:'M8 5v14m8-14v14',play:'M6 4v16l13-8Z',close:'M5 5l14 14M5 19 19 5',menu:'M2 5h20M2 12h20M2 19h20',
  sprout:'M3 21h18M12 21v-5c0-4-3-7-10-7 0 6 4 8 10 8m0-2c0-7 1-11 10-12 0 6-2 10-10 10',
  rain:'M6 15a5 5 0 1 1 1-10 6 6 0 0 1 11 2 4 4 0 1 1 0 8M9 13l-2 6m6-5-2 8m6-5-1 4',
  drop:'M12 2c3 6 8 8 8 13a8 8 0 1 1-16 0c0-5 5-7 8-13zM8 15q0 3 4 4',
  energy:'M13 2 3 14h8l-1 8 11-13h-9Z',
  people:'M13 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0ZM2 21v-2a5 5 0 0 1 5-5h4a5 5 0 0 1 5 5v2m0-17q7 4 0 8m2 3q4 1 4 6',
  book:'M12 6Q7 3 2 5v15q5-2 10 1 5-3 10-1V5q-5-2-10 1v15',
  pin:'M14.7 10a2.7 2.7 0 1 1-5.4 0 2.7 2.7 0 1 1 5.4 0M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0Z',
  mail:'M2 5h20v14H2ZM2 6l10 8L22 6',
  phone:'M6 2H3Q1 2 2 7Q6 20 18 22Q22 23 22 20V17L16 14L13 17Q8 14 7 11L10 8Z',
  cal:'M3 5h18v16H3ZM7 3v4m10-4v4M3 10h18M7 14h1m3 0h1m3 0h1m-9 3h1m3 0h1',
  download:'M12 3v13m-6-6 6 6 6-6M4 17v4h16v-4',plus:'M4 12h16M12 4v16',minus:'M4 12h16',
  land:'M1 13l7-8 5 6 3-3 7 6M3 21q3-8 19-6M8 22q3-6 14-5m-9 5q3-3 8-3M1 15l5 1m-5 1 3 1M16 4a1.5 1.5 0 1 1-3 0 1.5 1.5 0 1 1 3 0',
  lab:'M8 3h8M10 3v6L3 19q-1 2 2 2h14q3 0 2-2L14 9V3M7 14q3-2 5 0t5 0m-8 3h.1m4 1h.1'
};
const icon=(key,cls='')=>`<svg class="ico ${cls}" aria-hidden="true" viewBox="0 0 24 24"><path d="${paths[key]}"/></svg>`;
const badge=key=>`<span class="badge">${icon(key)}</span>`;
const image=(id,cls='',alt='')=>`<img class="${cls}" src="${photos[id]?'assets/'+id+'.webp':e(id)}" alt="${e(alt||photos[id])}">`;
const join=(a,fn)=>a.map(fn).join('\n');
const link=(id,title,cls='text-link',arrow='arrow')=>`<a class="${cls}" href="${id}.html">${e(title)}${arrow?icon(arrow):''}</a>`;
const ask=(subject,label=subject,cls='btn')=>`<a class="${cls}" href="contact.html?subject=${encodeURIComponent(subject)}">${e(label)}${icon('up')}</a>`;
const dl=(file,label='Download PDF',cls='text-link')=>`<a href="guides/${file}.pdf" class="${cls}" download>${e(label)}${icon('download')}</a>`;
const menu=[
  ['index','Home'],
  ['about','About',[['about','Who we are'],['journey','Our journey'],['approach','Our approach'],['themes','Thematic areas'],['team','Leadership & team'],['collaborators','Collaborators'],['impact','NCAICR in Nepal'],['awards','Awards & achievements']]],
  ['programs','Programs',[['programs','All programs'],['academy','NCAICR Academy'],['labs','NCAICR Labs'],['engage','Engage'],['projects','Projects'],['innovations','Innovations'],['research','Research']]],
  ['team','Team'],['events','Events'],['publications','Publications'],
  ['news','Media',[['news','News & updates'],['blog','Blog'],['gallery','Gallery'],['videos','Videos']]],
  ['get-involved','Get involved']
];
const brand=`<a class="brand" href="index.html" aria-label="NCAICR home"><img src="assets/emblem.webp" alt="NCAICR logo" width="60" height="60"><span>NCAICR</span></a>`;
function header(id){
  const exact=menu.some(m=>m[0]===id);
  return `<header><div class="nav-shell">
    ${brand}
    <nav id="nav" aria-label="Main navigation">
    ${join(menu,([url,label,sub])=>{
       const active=id===url||(!exact&&sub?.some(s=>s[0]===id));
       return `<div class="nav-item${active?' active':''}">
         <a href="${url}.html"${url===id?' aria-current="page"':''}>${label}</a>
         ${sub?`<button class="drop" aria-label="${label} menu" aria-expanded="false" aria-controls="sub-${url}">${icon('down')}</button>
         <div class="dropdown" id="sub-${url}" hidden>${join(sub,([u,n])=>`<a href="${u}.html"${u===id?' aria-current="page"':''}>${e(n)}</a>`)}</div>`:''}
       </div>`;
     })}
    </nav>
    <a class="btn contact-link" href="contact.html"${id==='contact'?' aria-current="page"':''}>Contact Us ${icon('up')}</a>
    <button class="hamburger" aria-controls="nav" aria-label="Navigation menu" aria-expanded="false">${icon('menu')}${icon('close')}</button>
  </div></header>`;
}
const news=[...site.updates].sort((a,b)=>b.date.localeCompare(a.date));
const footer=`<footer><div class="wrap">
  <div class="columns">
    <div>${brand}<p>${org}</p>
    <div class="social">${join(Object.entries(site.social).filter(([,url])=>url),([s,url])=>`<a href="${e(url)}"><img src="assets/${s}.svg" alt="${s}"></a>`)}</div></div>
    <div><h2>Organization</h2>${join([['about','About us'],['team','Our team'],['get-involved','Get involved'],['awards','Awards'],['whistleblowing','Whistleblowing']],([u,t])=>link(u,t,'',null))}</div>
    <div><h2>Quick links</h2>${join([['events','Events'],['projects','Projects'],['publications','Publications'],['blog','Blog'],['gallery','Gallery'],['contact','Contact']],([u,t])=>link(u,t,'',null))}</div>
    <div><h2>Contact</h2><address>
      <a href="${locationLink}">${icon('pin')}<span>Itahari–05, Sunsari<br>Koshi Province, Nepal</span></a>
      ${join([site.email,site.secondEmail].filter(Boolean),a=>`<a href="mailto:${e(a)}">${icon('mail')}${e(a)}</a>`)}
      <a href="${phone}">${icon('phone')}+977 ${site.phone}</a></address>
    </div>
  </div>
  <div class="foot-resources"><strong>${news.length?'Latest news':'Latest resources'}</strong>${news.length?join(news.slice(0,3),(item,i)=>link('update-'+(i+1),item.title)):join(guides,([,title,,file])=>dl(file,title))}</div>
  <div class="copyright"><span>© <span id="year">${new Date().getFullYear()}</span> NCAICR. All rights reserved.</span>${link('index','Home','',null)}</div>
</div></footer>`;
const titles={};
function page(id,title,body,section='',intro='',custom=false){
  const h=id==='index';
  titles[id]=title;
  const group=section?link(section[0],section[1],'',null)+icon('next'):'';
  if (['news','blog','gallery','videos'].includes(id)) {
    const mediaItems=menu.find(row=>row[0]==='news')[2];
    body='<nav class="subnav" aria-label="Media pages">'+join(mediaItems,([u,n])=>'<a href="'+u+'.html"'+(u===id?' aria-current="page"':'')+'>'+e(n)+'</a>')+'</nav>'+body;
  }
  const inner=h?body:`<div class="wrap inner">
    <nav aria-label="Breadcrumb" class="crumbs"><a href="index.html">Home</a>${icon('next')}${group}<span aria-current="page">${e(title)}</span></nav>
    ${custom?'':`<div class="page-title"><h1>${e(title)}</h1>${intro?`<p>${e(intro)}</p>`:''}</div>`}
    ${body}</div>`;
  writeFileSync(new URL('../'+id+'.html',import.meta.url),`<!doctype html>
<html lang="en"><head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="theme-color" content="#063f32">
  <meta name="description" content="${e(intro||title+' | '+org)}">
  <title>${h?'NCAICR | '+org:e(title)+' | NCAICR'}</title>
  <link rel="icon" href="assets/favicon.png">
  <link rel="apple-touch-icon" href="assets/logo.png">
  <link rel="preload" href="assets/fonts/newsreader.woff" as="font" type="font/woff" crossorigin>
  <link rel="stylesheet" href="style.css">
  <script defer src="app.js"></script>
</head><body class="page-${id}">
<a class="skip" href="#main">Skip to content</a>
${header(id)}
<main id="main">${inner}</main>
${footer}
</body></html>\n`);
}
const about=['about','About'],pr=['programs','Programs'],media=['news','Media'];
function shortcuts(rows){
  return `<div class="shortcuts">${join(rows,([sym,url,title,note])=>`<a href="${url}.html">${icon(sym,'spot')}<span><strong>${e(title)}</strong><small>${e(note)}</small></span>${icon('up')}</a>`)}</div>`;
}
const slides=[
 ['terraces','Growing a resilient<br>future for <em>Nepal.</em>','We connect farmers, researchers and communities to advance sustainable agriculture and build climate resilience across Nepal.','about','About NCAICR','programs','Our programs'],
 ['farmer','From the soil<br>to the <em>classroom.</em>','Explore ways farmers and students can compare crops, tools and water use in the field.','programs','Our programs','publications','Field resources'],
 ['lake','Bring your ideas<br>to the <em>field.</em>','Work with us on practical answers to the challenges facing Nepal’s farming communities.','get-involved','Get involved','projects','View projects']
];
page('index','Home',`<section class="hero" aria-label="NCAICR highlights" aria-roledescription="carousel">
  <video muted playsinline loop preload="none" poster="assets/terraces.webp" aria-hidden="true"></video>
  <div class="wrap hero-layout">
    <div class="hero-content">
      <div class="eyebrow">${org}</div>
      <div class="slides" aria-live="polite">
        ${join(slides,([id,title,desc,url,btn,other,second],i)=>`<div class="slide" data-photo="${id}"${i?' hidden':''}>
         <h${i?2:1}>${title}</h${i?2:1}><p>${desc}</p>
         <div class="actions">${link(url,btn,'btn sun')}${link(other,second,'btn glass',null)}</div>
        </div>`)}
      </div>
    </div>
    <div class="hero-bottom">
      <div class="stepper"><span id="current">01</span><span class="track"><i></i></span>03<button id="motion" aria-label="Pause background video">${icon('pause')}${icon('play')}</button></div>
      <div class="switch"><button class="circle prev" aria-label="Previous slide">${icon('arrow')}</button><button class="circle next" aria-label="Next slide">${icon('arrow')}</button></div>
    </div>
  </div>
</section>
<nav class="home-nav" aria-label="Explore NCAICR"><div class="wrap">${shortcuts([
  ['sprout','themes','Thematic areas','Our six priorities'],
  ['land','projects','Projects','Explore project concepts'],
  ['book','publications','Field resources','Download worksheets'],
  ['people','team','Our team','Meet our people']
])}</div></nav>`,'','Agricultural innovation, climate adaptation and rural livelihoods in Nepal. Explore resources and contact NCAICR in Itahari.');


function editorial(title,eyebrow,photo,text,actions=''){
  return `<div class="editorial"><div class="copy"><div class="eyebrow">${eyebrow}</div><h1>${title}</h1>${text}
    ${actions?`<div class="actions">${actions}</div>`:''}</div>${image(photo,'feature-photo')}</div>`;
}
page('about','Who we are',editorial('About NCAICR','Who we are','farmer',`
  <p class="lead">We bring agricultural research closer to the people who grow Nepal’s food.</p>
  <p>The ${org} is based in Itahari, Sunsari. Our aim is to help farming families adapt to changing rainfall, care for their soil and water, and earn more from what they grow.</p>
  <p>We start with farmers’ questions and bring local knowledge into research, training and the design of new tools.</p>`,
  link('themes','Thematic areas','btn')+link('team','Meet our team'))+
  shortcuts([['book','journey','Our journey','How we began'],['sprout','approach','Our approach','From plan to action'],['people','collaborators','Collaborators','Partner with us'],['pin','impact','NCAICR in Nepal','View our map']]),'','',true);
page('journey','Our journey',editorial('Our journey','Itahari, Nepal','terraces',`
  <p class="lead">NCAICR’s story begins in Itahari, Sunsari.</p><p>The 2083 BS draft constitution sets out a center where engineering, climate science and farmers’ experience inform one another.</p>
  <p>Its priorities range from improving tools for irrigation to helping rural businesses store and sell crops. The common question is how farming families can sustain their livelihoods as local conditions change.</p>`,ask('Work with our team')+link('approach','Our approach')),about,'',true);

function grid(items,n=3){return `<div class="grid col-${n}">${items.join('\n')}</div>`}
function filters(items,label){
  return `<div class="filters" role="group" aria-label="${label}">${join(items,([value,name],i)=>`<button data-filter="${value}" aria-pressed="${!i}">${e(name)}</button>`)}</div>`;
}
function story(img,title,text,action,tag='',attr=''){
  return `<article class="story" ${attr}>${img?image(img):''}<div class="story-body">${tag?`<div class="tag">${tag}</div>`:''}<h2>${e(title)}</h2><p>${e(text)}</p>${action}</div></article>`;
}
function box(sym,title,content,action='',attrs=''){
  return `<article class="box" ${attrs}>${badge(sym)}<h2>${e(title)}</h2>${content}${action}</article>`;
}
function notice(icon,title,text,action=''){
  return `<div class="notice">${badge(icon)}<div><h2>${title}</h2><p>${text}</p></div>${action}</div>`;
}
page('approach','From plan to action',grid(approach.map(([symbol,title,items])=>box(symbol,title,`<ul>${join(items,item=>'<li>'+item+'</li>')}</ul>`)),4),about,'Our approach to bringing new ideas from research into the field.');
page('themes','Our thematic areas',grid(topics.map(([sym,title,description])=>box(sym,title,'<p>'+description+'</p>',ask('Discuss '+title.toLowerCase(),'Discuss this area','text-link')))),about,'Six priorities for farming in a changing climate.');
page('awards','Awards & achievements',site.awards.length?grid(site.awards.map(a=>story('',a.title,a.description,''))):
  notice('sprout','No awards announced','There are no public award announcements at this time.',link('news','News & updates','btn')),about);

const partnerList=site.partners.length?site.partners.map(p=>story(p.logo,p.name,p.scope,`<a href="${e(p.url)}" class="text-link">Visit website ${icon('up')}</a>`,'',`data-group="${e(p.scope)}"`)):
 opportunities.map(([s,title,group,text])=>box(s,title,`<p>${text}</p>`,ask('Propose a partnership','Propose a partnership','text-link'),`data-group="${group}"`));
page('collaborators',site.partners.length?'Our partnerships':'Partnership opportunities',
 filters([['all','All'],['National','National'],['International','International']],'Partnership scope')+grid(partnerList,4)+'<p id="no-results" hidden>No partners listed for this region.</p>',about,
 'We welcome proposals from organizations working on food security, climate adaptation and rural livelihoods.');

function person([name,role,src],i){
  const group=i>=9?'staff':role==='Member'?'member':'officer';
  const initials=name.replace('Er. ','').split(' ').map(x=>x[0]);
  return `<article class="person" data-group="${group}">
   <div class="portrait">${src?image(src,'',name):`<span aria-hidden="true">${initials[0]+initials.at(-1)}</span>`}</div>
   <div><h2>${e(name)}</h2><p>${e(role)}</p></div>
  </article>`;
}
const teamOrder=site.team.map((t,i)=>i).sort((a,b)=>Number(!site.team[a][2])-Number(!site.team[b][2]));
page('team','Leadership & team',filters([['all','Everyone'],['officer','Office bearers'],['member','Members'],['staff','Executive team']],'Team roles')+
  grid(teamOrder.map(i=>person(site.team[i],i)),4),about);

const programsInfo=[['academy','NCAICR Academy','discussion','Field school'],['labs','NCAICR Labs','solar','Applied research'],['engage','Engage','soil','Get involved']];
page('programs','Our programs',grid(programsInfo.map(([id,title,img,tag],i)=>story(img,title,programs[i].text,link(id,'Explore '+title),tag)))+
  shortcuts([['land','projects','Projects','Concepts for collaboration'],['energy','innovations','Innovations','Technology on the farm'],['lab','research','Research','Explore a field question']]),'','Explore our flagship initiatives in field education, applied research and community participation.');
programsInfo.forEach(([id,title],i)=>{
  const p=programs[i];
  page(id,title,`<nav class="subnav" aria-label="Program areas">${join(programsInfo,([key,name])=>`<a href="${key}.html" ${id===key?'aria-current="page"':''}>${name}</a>`)}</nav>
  <div class="section-row"><h2>${p.title}</h2>${ask(p.action)}</div>`+
  grid(p.cards.map(([img,name,desc])=>story(img,name,desc,ask(i===2?name:'Ask about '+name.toLowerCase(),i===2?'Get involved':'Ask about this','text-link'))),p.cards.length),pr,p.text);
});
const projects=site.projects.length?site.projects:concepts;
page('projects',site.projects.length?'Featured projects':'Project concepts',grid(projects.map(p=>story(p.image,p.title,p.text,ask('Discuss '+p.title,'Discuss this project','text-link'),e(p.status||'Concept'))),4),pr,site.projects.length?'Explore NCAICR’s work in Nepal.':'Ideas for collaboration with growers, researchers and local partners.');
page('innovations','Technology on the farm',grid(innovations.map(([img,tag,title,question,text])=>story(img,title,question,`<details><summary>Learn more ${icon('down')}</summary><p>${e(text)}</p>${ask('Discuss '+title.toLowerCase(),'Discuss this innovation','text-link')}</details>`,tag)),2),pr,'Practical questions about innovations for irrigation and crop protection.');
page('research','Research focus',`<div class="article-banner">${image('lake')}<div><div class="eyebrow">Research focus</div><h1>Can better farm tools give women more time?</h1></div></div>
  <article class="reading">
   <p class="lead">A tool can save hours in the field and still take a day to repair. We explore what to measure when comparing the time, cost and physical effort of different ways to irrigate crops.</p>
   <h2>Who saves time when a farm changes tools?</h2><p>Consider a household switching from carrying buckets to using a shared irrigation pump. The pump may shorten watering time. It can also add a trip to arrange access, time waiting for a turn and new repair costs.</p>
   <h2>A question for the field</h2><p>Ask each person involved to record setup, travel, watering and cleanup time separately. Compare similar plots over several weeks. Include maintenance and ask who decides when the equipment is used.</p>
   <p>This is a proposed study design. It describes what to measure before making claims about time savings.</p><div class="hashtags">#WomenInAgriculture &nbsp; #FarmTechnology</div>
   ${dl('irrigation-log','Get the field log','btn')}</article>`,pr,'',true);

const display=d=>new Date(d+'T12:00:00').toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric'});
page('events','Recent and upcoming events',site.events.length?grid(site.events.map(t=>box('cal',t.title,`<time datetime="${t.date}">${display(t.date)}</time> · ${e(t.time)} · ${e(t.location)}<p>${e(t.description)}</p><p>Presenter · ${e(t.presenter)}<br>Organizer · ${e(t.organizer)}</p>`,ask('Event — '+t.title,'Ask about this event','text-link')))):
  notice('cal','No events scheduled','Interested in a field demonstration or a workshop for your cooperative?',ask('Suggest an event')));
page('publications','Publications',grid(guides.map(([sym,title,desc,file])=>box(sym,title,`<p>${e(desc)}</p><small>Fillable PDF · 1 page</small>`,dl(file,'Download PDF','btn')))),'','Use these field worksheets on your farm, in the classroom or with a cooperative. Fill them in digitally or print a copy.');
page('get-involved','Get involved',editorial('Bring an idea from your field','Get involved','discussion',`<p class="lead">Tell us about a farming challenge, suggest a training topic or propose a research partnership.</p>
  <p>We welcome ideas from growers, cooperatives, students, researchers and entrepreneurs.</p>`,ask('Pitch an idea')+ask('Volunteer','Volunteer with us','text-link'))+
  shortcuts([['people','collaborators','Partnerships','Work with the center'],['sprout','engage','Engage','Host a demonstration'],['book','events','Events','Suggest a workshop']]),'','',true);

page('blog','Blog',editorial('What a single farm record can tell us','Field notes','soil',`<p class="lead">Two neighbors irrigate tomatoes on the same day. One runs a pump for 20 minutes, the other for 40. Which plot used more water?</p>
  <p>Time alone cannot tell us. A pump delivering 30 liters a minute for 20 minutes moves 600 liters. A smaller pump delivering 10 liters a minute for 40 minutes moves only 400 liters.</p>
  <p>To compare the fields fairly, record the plot area and recent rain as well. Divide liters by square meters to find the equivalent depth of water applied in millimeters. Keep track of crop growth and harvest before drawing conclusions.</p>`,dl('irrigation-log','Get the irrigation log','btn')),media,'',true);
news.forEach((item,i)=>page('update-'+(i+1),item.title,`<article class="reading"><time>${display(item.date)}</time>${item.image?image(item.image):''}<p>${e(item.text)}</p></article>`,media));
page('news','News & updates',news.length?grid(news.map((u,i)=>story(u.image||'discussion',u.title,u.excerpt,link('update-'+(i+1),'Read more'),(u.press?'Press release · ':'')+display(u.date)))):
  `<div class="news-layout">${story('discussion','What a single farm record can tell us','One pump runs twice as long as another. Which plot used more water? Two measurements can help answer the question.',link('blog','Read more'),'Field notes')}
  <div class="updates"><h2>Recent updates</h2>
    <a href="publications.html"><strong>Field worksheets are available ${icon('up')}</strong>Download three free tools for planning and record keeping.</a>
    <a href="projects.html"><strong>Explore project concepts ${icon('up')}</strong>Find questions for a local research partnership.</a>
    <h2>Press releases</h2><p>No press releases have been issued here.</p>
  </div></div>`);
page('gallery','Field gallery',grid(Object.entries(photos).map(([name,caption])=>`<a class="gallery-item" href="assets/${name}.webp">${image(name)}<span>${e(caption)}${icon('up')}</span></a>`))+
  `<dialog aria-labelledby="caption"><button aria-label="Close image" class="circle dismiss">${icon('close')}</button><div id="full-image"></div><div class="gallery-controls"><button class="circle prev" aria-label="Previous image">${icon('arrow')}</button><p id="caption" aria-live="polite"></p><button class="circle next" aria-label="Next image">${icon('arrow')}</button></div></dialog>`,media,'AI-generated illustrations of agricultural themes in Nepal. They do not document specific NCAICR activities.');
page('videos','Videos',`<figure class="film"><video controls playsinline preload="metadata" poster="assets/terraces.webp" src="assets/terraces.mp4" aria-label="Terraces at sunrise"></video>
  <figcaption>Terraces at sunrise · 20-second silent loop made from an illustrated landscape.</figcaption></figure>`+join(site.videos,v=>`<a class="text-link" href="${e(v.url)}">${e(v.title)}${icon('up')}</a>`),media);


const stats=site.statistics.length?site.statistics:[[topics.length,'Thematic areas'],[site.team.length,'Team members'],[guides.length,'Field worksheets']];
page('impact','NCAICR in Nepal',`<div class="impact-layout"><div>
  ${filters([['all','All'],['Ongoing','Ongoing'],['Completed','Completed']],'Project status')}
  ${site.projects.length?`<div class="totals">${join(['Ongoing','Completed'],s=>`<b>${s} projects · ${site.projects.filter(p=>p.status===s).length}</b>`)}</div>`:''}
  ${join(site.projects,p=>`<a href="projects.html" class="text-link" data-group="${p.status}">${e(p.title)} ${icon('arrow')}</a>`)}
  <p id="no-results" aria-live="polite" ${site.projects.length?'hidden':''}>No projects are listed on the map yet.</p>
  ${link('projects',site.projects.length?'Featured projects':'Explore project concepts')}
  </div>
  <div class="map">
    <div class="viewport" tabindex="0" aria-label="Scrollable map of Nepal">
      <div class="graphic"><img src="assets/nepal.svg" alt="Nepal with NCAICR office in Itahari" width="870" height="530"><span class="office">Itahari</span>
       ${join(site.projects.filter(p=>Number.isFinite(p.lat)&&Number.isFinite(p.lng)),p=>`<a href="projects.html" title="${e(p.title)}" aria-label="${e(p.title)}" data-group="${p.status}" class="pin" style="left:${(p.lng-79.8)*100/8.7}%;top:${(30.7-p.lat)*112/5.3}%"></a>`)}
      </div>
    </div>
    <div class="zoom"><button aria-label="Zoom in">${icon('plus')}</button><button aria-label="Zoom out" disabled>${icon('minus')}</button></div>
  </div>
 </div>
 <div class="numbers"><h2>NCAICR in numbers</h2>${join(stats,([n,l])=>`<div><strong>${n}</strong>${e(l)}</div>`)}</div>`,about,
 'Our central office is in Itahari–05, Sunsari, in Koshi Province. We welcome research and training proposals from across Nepal.');
page('whistleblowing','Raise a concern',`<div class="reading left"><p class="lead">For guidance on reporting a concern, contact the office at <a href="${phone}">${site.phone}</a> and ask for a suitable reporting contact.</p>
 <p>The general email inbox is not a dedicated reporting channel. Please do not include sensitive information in an initial inquiry.</p>
 <a href="${phone}" class="btn">Call the office ${icon('phone')}</a></div>`,about);
page('contact','Contact us',`<div class="contact-layout"><div>
  <h1>Contact us</h1>
  <p>For questions about our programs, partnership ideas or general inquiries, get in touch with our team in Itahari.</p>
  <address>
    <a href="${locationLink}">${badge('pin')}<span><strong>Central office</strong>${address}</span></a>
    <a href="mailto:${site.email}">${badge('mail')}<span><strong>Email</strong>${site.email}</span></a>
    <a href="${phone}">${badge('phone')}<span><strong>Phone</strong>+977 ${site.phone}</span></a>
  </address></div>
  <form id="inquiry" action="mailto:${site.email}" method="post" enctype="text/plain">
    <h2>Write to us</h2>
    <div class="pair">
      <label>Your name<input name="sender" autocomplete="name" required maxlength="80"></label>
      <label>Your email<input name="reply" type="email" autocomplete="email" required maxlength="120"></label>
    </div>
    <label>Subject<input name="subject" required maxlength="130" value="General inquiry"></label>
    <label>Message<textarea name="message" rows="5" required maxlength="1000"></textarea></label>
    <div class="actions"><button type="submit" class="btn">Open email app ${icon('up')}</button>
    <button type="button" id="copy" class="text-link">Copy message</button></div>
    <output aria-live="polite">Review and send the draft in your email app. You can also copy your message and email it to ${site.email}.</output>
  </form></div>`,'','',true);
console.log(Object.keys(titles).length+' static pages rendered.');

