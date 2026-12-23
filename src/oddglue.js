// OddGlue Threads. One script, three jobs. ogInput is "<job>\n<payload>" and T holds the texts of one language.
const LIMIT={page:15000,eval:5000,photo:25}
// Threads only lists the 1080p tracks for a desktop browser navigation.
const DESKTOP={
 'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
 'Accept':'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8','Accept-Language':'en-US,en;q=0.9',
 'Sec-Fetch-Mode':'navigate','Sec-Fetch-Site':'none','Sec-Fetch-Dest':'document','Sec-Fetch-User':'?1','Upgrade-Insecure-Requests':'1'}
function within(promise,ms){
 return new Promise((resolve,reject)=>{
  const timer=Timer.schedule(ms,false,()=>reject(Error('timeout')))
  promise.then(v=>{timer.invalidate();resolve(v)},e=>{timer.invalidate();reject(e)})
 })
}
const codeOf=s=>(String(s||'').match(/\/(?:post|t)\/([\w-]+)/)||[])[1]||''
const media=u=>typeof u==='string'&&/^https:\/\/(?:[a-z0-9-]+\.)+(?:cdninstagram\.com|fbcdn\.net|fbsbx\.com)\/[^\s\\]+$/i.test(u)
const area=x=>(+x.width||0)*(+x.height||0)
const label=x=>Math.min(+x.width||0,+x.height||0)+'p'
const fill=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k])
function signedIn(text){
 const ids=[...text.matchAll(/"(?:USER_ID|NON_FACEBOOK_USER_ID)"\s*:\s*"(\d+)"/g)].map(m=>m[1])
 return ids.some(x=>x!=='0')
}
const unxml=s=>s.replace(/^\s*<!\[CDATA\[|\]\]>\s*$/g,'').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#38;|&amp;/g,'&').trim()
const attr=(s,k)=>((' '+s).match(new RegExp('\\s'+k+'\\s*=\\s*"([^"]*)"'))||[])[1]||''
function tracksOf(xml){
 const out={video:[],audio:[],seconds:0}
 const time=xml.match(/mediaPresentationDuration="PT(?:(\d+)H)?(?:(\d+)M)?(?:([\d.]+)S)?"/)
 if(time)out.seconds=(+time[1]||0)*3600+(+time[2]||0)*60+(+time[3]||0)
 // Segmented, protected and multi-period manifests cannot be saved as one file.
 if((xml.match(/<Period\b/g)||[]).length>1)return out
 for(const set of xml.matchAll(/<AdaptationSet\b([^>]*)>([\s\S]*?)<\/AdaptationSet>/g)){
  if(/<(?:SegmentTemplate|SegmentList|ContentProtection)\b/.test(set[2]))continue
  const shared=set[2].split(/<Representation\b/)[0]
  for(const r of set[2].matchAll(/<Representation\b((?:[^>"]|"[^"]*")*?)(?:\/>|>([\s\S]*?)<\/Representation>)/g)){
   const get=k=>attr(r[1],k)||attr(set[1],k),kind=get('contentType')||get('mimeType').split('/')[0]
   const base=/<BaseURL[^>]*>([\s\S]*?)<\/BaseURL>/
   const url=unxml(((r[2]||'').match(base)||shared.match(base)||[])[1]||'')
   if(out[kind]&&media(url))out[kind].push({url,width:+get('width'),height:+get('height'),bandwidth:+get('bandwidth')||0})
  }
 }
 out.video.sort((a,b)=>area(b)-area(a)||b.bandwidth-a.bandwidth)
 out.audio.sort((a,b)=>b.bandwidth-a.bandwidth)
 return out
}
// Photos cannot store VP9, so one conversion is unavoidable. Spend bits generously: an 80 MB budget up to 20 Mbps,
// and never less than four times the bitrate Threads delivered.
function kilobits(track,seconds){
 const budget=seconds?Math.min(20000,640000/(seconds+1)):12000
 return Math.round(Math.max(budget,track.bandwidth/1000*4,4000))
}
function itemOf(m){
 if(m.video_dash_manifest||m.video_versions?.length||m.media_type===2){
  const tracks=tracksOf(m.video_dash_manifest||''),best=tracks.video[0]
  const plain=(m.video_versions||[]).filter(x=>media(x.url)).sort((a,b)=>area(b)-area(a))[0]
  // The ready-made file needs no conversion. Convert only when that gains resolution.
  const hd=best&&(!plain||area(best)>area(plain))?best:null
  return hd||plain?{type:'video',hd,kb:hd?kilobits(hd,tracks.seconds):0,audio:hd&&tracks.audio[0],plain,score:2e9+area(hd||plain)}:null
 }
 return photoItem(m.image_versions2?.candidates||[],m.original_width,m.original_height)
}
function photoItem(candidates,w,h){
 const exact=x=>Number(+w>0&&+h>0&&+x.width===+w&&+x.height===+h)
 const ordered=candidates.filter(x=>x&&media(x.url)).sort((a,b)=>exact(b)-exact(a)||area(b)-area(a))
 if(!ordered.length)return null
 return {type:'image',w,h,candidates:ordered,photos:[...new Set(ordered.map(x=>x.url))],score:area(ordered[0])}
}
// Only the requested post counts. Replies, suggestions and quoted posts are other people's posts.
function parsePost(texts,code){
 const nodes=[],items=new Map()
 for(const text of texts){
  if(!code||!text.includes(code))continue
  let root
  try{root=JSON.parse(text.replace(/("(?:pk|id)"\s*:\s*)(\d{16,})(?=\s*[,}])/g,'$1"$2"'))}catch(_){continue}
  const stack=[root]
  while(stack.length){
   const n=stack.pop()
   if(!n||typeof n!=='object')continue
   if(n.code===code&&('media_type' in n||n.carousel_media||n.video_versions||n.image_versions2))nodes.push(n)
   for(const k in n)if(n[k]&&typeof n[k]==='object')stack.push(n[k])
  }
 }
 // The page can repeat a post in part. The fullest copy sets the order, the others only fill gaps.
 const size=n=>n.carousel_media?.length||0
 nodes.sort((a,b)=>size(b)-size(a))
 for(const n of nodes){
  if(size(nodes[0])&&!size(n))continue
  for(const [i,m] of (size(n)?n.carousel_media:[n]).entries()){
   const id=String(m.pk||m.id||i).split('_')[0],item=itemOf(m),old=items.get(id)
   if(item?.type==='image'&&old?.type==='image'&&(m.pk||m.id)){
    const precise=old.w>0&&old.h>0?old:item
    items.set(id,photoItem([...old.candidates,...item.candidates],precise.w,precise.h))
   }else if(item&&(!old||item.score>old.score))items.set(id,item)
  }
 }
 return {found:nodes.length>0,items:[...items.values()]}
}
const nothing={ok:false,found:false,signed:false,items:[]}
async function viaRequest(url,want){
 try{
  const req=new Request(url)
  req.headers=DESKTOP;req.timeoutInterval=LIMIT.page/1000
  const html=await within(req.loadString(),LIMIT.page)
  const code=codeOf(req.response?.url)||codeOf((html.match(/<link[^>]+rel="canonical"[^>]*>/)||[''])[0])||want
  if(want&&code!==want)return {...nothing,ok:true,signed:signedIn(html)}
  return {ok:true,signed:signedIn(html),...parsePost([...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m=>m[1]),code)}
 }catch(_){return nothing}
}
// Mobile page: usually 720p at most, but it keeps working if Threads turns the desktop request away.
async function viaWebView(url,want){
 try{
  const view=new WebView()
  try{await within(view.loadURL(url),LIMIT.page)}catch(e){if(e.message!=='timeout')throw e}
  const js='(()=>{const c='+codeOf.toString()+',code=c(location.pathname),t=Array.from(document.querySelectorAll("script"),s=>s.textContent);'+
   'return JSON.stringify({code:/(^|\\.)threads\\.(com|net)$/.test(location.hostname)?code:"",signed:('+signedIn.toString()+')(t.join("\\n")),texts:code?t.filter(s=>s.includes(code)):[]})})()'
  const page=JSON.parse(await within(view.evaluateJavaScript(js),LIMIT.eval))
  if(want&&page.code!==want)return {...nothing,ok:true,signed:page.signed}
  return {ok:true,signed:page.signed,...parsePost(page.texts,page.code)}
 }catch(_){return nothing}
}
async function post(input){
 const m=input.match(/(?:^|[\s<("'])(?:https?:\/\/)?(?:www\.)?threads\.(?:net|com)\/(share\/[\w-]+|t\/[\w-]+|(?:@[\w.-]+\/)?post\/[\w-]+)/i)
 if(!m)return {state:'error',message:T.badLink}
 const url='https://www.threads.com/'+m[1],want=codeOf(url)
 const desktop=await viaRequest(url,want)
 const mobile=desktop.items.length?null:await viaWebView(url,want)
 const page=mobile?.items.length?mobile:desktop
 if(!page.items.length){
  if(!desktop.ok&&!mobile.ok)return {state:'error',message:T.network}
  if(desktop.found||mobile.found)return {state:'error',message:T.noMedia}
  return {state:'login',message:desktop.signed||mobile.signed?T.noAccess:T.signInFirst}
 }
 const many=page.items.length>1
 const items=page.items.map((x,i)=>{
  const n=many?fill(T.nth,{n:i+1}):'',id='og-'+UUID.string().replace(/-/g,'').toLowerCase()
  if(x.type==='image')return {type:'image',id,photos:JSON.stringify(x.photos),lost:n+T.photoLost}
  const v=x.hd?.url||'',a=x.audio?.url||'',p=x.plain?.url||''
  return {type:'video',id,hd:v?'yes':'no',video:v,hasAudio:a?'yes':'no',audio:a,hasPlain:p?'yes':'no',plain:p,job:v+'\n'+(a||'-')+'\n'+x.kb+'\n',
   lower:x.hd&&x.plain?n+fill(T.lower,{hd:label(x.hd),p:label(x.plain)}):'',lost:n+T.videoLost}
 })
 return {state:'ready',items,hasNote:'no',note:''}
}
// Shortcuts rewrites signed photo links, so photos are requested here with the link untouched.
async function photo(list){
 for(const url of JSON.parse(list)){
  if(!media(url))continue
  try{
   const req=new Request(url)
   req.timeoutInterval=LIMIT.photo;req.headers={'Accept':'image/*','Referer':'https://www.threads.com/'}
   const bytes=await req.load(),mime=String(req.response?.mimeType||'').toLowerCase().split(';')[0]
   if(req.response?.statusCode!==200)continue
   const buffer=bytes.toBase64String()
   const ext=buffer.startsWith('/9j/')?'jpg':buffer.startsWith('iVBORw0KGgo')?'png':buffer.startsWith('R0lGOD')?'gif':
    buffer.startsWith('UklGR')&&buffer.slice(11,16)==='XRUJQ'?'webp':/^image\/(avif|heic|heif)$/.test(mime)?mime.slice(6):''
   const pic=ext&&Image.fromData(bytes)
   if(pic&&pic.size.width>0&&pic.size.height>0)return {state:'ok',ext,buffer}
  }catch(_){}
 }
 return {state:'error'}
}
// The only screen this script ever shows. The session stays in Scriptable's own web view storage.
async function login(message){
 const ask=new Alert()
 ask.title='OddGlue Threads';ask.message=message
 ask.addAction(T.openLogin);ask.addCancelAction(T.cancel)
 if(await ask.presentAlert()<0)return {state:'stop'}
 const view=new WebView()
 try{await within(view.loadURL('https://www.threads.com/login'),LIMIT.page)}catch(_){}
 await view.present(false)
 return {state:'done'}
}
let result
try{
 const cut=ogInput.indexOf('\n'),payload=ogInput.slice(cut+1)
 result=await ({post,photo,login})[ogInput.slice(0,cut)](payload)
}catch(e){result={state:'error',message:T.crash+' ('+(+e.line||'?')+')'}}
Script.setShortcutOutput(result)
Script.complete()
