// Scriptable stand-ins. SCN, FIX and STATE are injected by verify.py. STATE.login changes after the sign-in page closes.
let received=null
const log={requests:[],presented:0,alerts:[]}
const wait=ms=>new Promise(r=>setTimeout(r,ms)),never=()=>new Promise(()=>{})
const Script={setShortcutOutput:x=>received=x,complete:()=>{}}
const Timer={schedule:(ms,_,cb)=>{let on=true;setTimeout(()=>on&&cb(),SCN.fast?ms/50:ms);return {invalidate(){on=false}}}}
const A64='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
const b64=b=>{let s='';for(let i=0;i<b.length;i+=3){const n=(b[i]<<16)|((b[i+1]||0)<<8)|(b[i+2]||0);s+=A64[n>>18]+A64[n>>12&63]+(i+1<b.length?A64[n>>6&63]:'=')+(i+2<b.length?A64[n&63]:'=')}return s}
const unb64=s=>{const o=[];s=s.replace(/=+$/,'');for(let i=0,v=0,n=0;i<s.length;i++){v=(v<<6|A64.indexOf(s[i]))&0xffffff;n+=6;if(n>=8){n-=8;o.push(v>>n&255)}}return o}
const Data={fromBase64String:s=>({toRawString:()=>decodeURIComponent(unb64(s).map(b=>'%'+b.toString(16).padStart(2,'0')).join(''))})}
const UUID={string:()=>'xxxxxxxx-xxxx-4xxx-8xxx-xxxxxxxxxxxx'.replace(/x/g,()=>'0123456789ABCDEF'[Math.random()*16|0])}
const Image={fromData:d=>d.bad?null:({size:{width:10,height:10}})}
const cdn=n=>'https://scontent.cdninstagram.com/o1/'+n+'?_nc=a%7Cb&oh=SECRET&oe=ABC'
const xml=s=>s.replace(/&/g,'&amp;')
const rep=(w,h,bw,n,codec)=>'<Representation bandwidth="'+bw+'" codecs="'+(codec||'vp09.00.40.08.00.01.01.01.00')+'" mimeType="video/mp4" width="'+w+'" height="'+h+'"><BaseURL>'+xml(cdn(n))+'</BaseURL></Representation>'
const mpd=(reps,audio='snd.m4a',extra='')=>'<MPD mediaPresentationDuration="PT3S"><Period><AdaptationSet contentType="video">'+extra+reps.join('')+'</AdaptationSet>'+(audio?'<AdaptationSet contentType="audio"><Representation bandwidth="9" codecs="mp4a.40.2" mimeType="audio/mp4"><BaseURL>'+xml(cdn('low.m4a'))+'</BaseURL></Representation><Representation bandwidth="99" codecs="mp4a.40.5" mimeType="audio/mp4"><BaseURL>'+xml(cdn(audio))+'</BaseURL></Representation></AdaptationSet>':'')+'</Period></MPD>'
const CODE='DfYYccSm-XE'
const plain=[{type:101,width:360,height:640,url:cdn('plain360.mp4')}]
const vid=(pk,m,vv=plain)=>({pk,media_type:2,video_dash_manifest:m,video_versions:vv,image_versions2:{candidates:[{url:cdn('cover.jpg'),width:9,height:9}]}})
const pic=(pk,n='a.jpg')=>({pk,media_type:1,original_width:1080,original_height:1350,image_versions2:{candidates:[{url:cdn('crop.jpg'),width:2000,height:2000},{url:cdn(n),width:1080,height:1350},{url:cdn('b.jpg'),width:640,height:800}]}})
const own=m=>({...m,code:CODE})
const page=(nodes,uid='777')=>'<html><link rel="canonical" href="https://www.threads.com/@x/post/'+CODE+'"/><script>{"USER_ID":"'+uid+'"}</script><script type="application/json">'+JSON.stringify({a:nodes})+'</script></html>'
const HD=mpd([rep(720,1280,5,'low.mp4'),rep(1080,1920,3,'sd1080low.mp4'),rep(1080,1920,9,'sd1080.mp4')])
const other={pk:'99',code:'OTHERpost11',...vid('99',mpd([rep(2160,3840,99,'foreign.mp4')]))}
const P={
 full56:page([own({pk:'1',media_type:8,carousel_media:[pic('2'),vid('3',mpd([rep(1080,1920,2000000,'low.mp4'),rep(1080,1920,2813640,'src56.mp4')],'a56.m4a').replace('PT3S','PT56S')),pic('4','c.jpg')]})]),
 hd:page([own(vid('1',HD)),other]),
 pq:page([own(vid('1',mpd([rep(1080,1920,9,'pq1080.mp4')])))]),
 avc:page([own(vid('1',mpd([rep(1080,1920,9,'avc1080.mp4')])))]),
 odd:page([own(vid('1',mpd([rep(720,1280,9,'odd.mp4')])))]),
 long:page([own(vid('1',mpd([rep(1080,1920,9,'long60.mp4')],'long.m4a')))]),
 ntsc:page([own(vid('1',mpd([rep(720,1280,9,'ntsc.mp4')],'long.m4a')))]),
 silent:page([own(vid('1',mpd([rep(1080,1920,9,'sd1080.mp4')],'')))]),
 same:page([own(vid('1',mpd([rep(360,640,9,'sd1080.mp4')])))]),
 plainonly:page([own(vid('1',''))]),
 segmented:page([own(vid('1',mpd([rep(1080,1920,9,'sd1080.mp4')],'snd.m4a','<SegmentTemplate media="x"/>')))]),
 noplain:page([own(vid('1',HD,[]))]),
 photo:page([own(pic('1'))]),
 noSize:page([own({...pic('1'),original_width:null,original_height:null})]),
 duplicate:page([own(pic('1')),own({pk:'1',media_type:1,image_versions2:{candidates:[{url:cdn('bigger.jpg'),width:2500,height:2500}]}})]),
 nextBest:page([own(pic('1','bad.jpg'))]),
 mixed:page([own({pk:'1',media_type:8,carousel_media:[pic('2'),vid('3',HD),pic('4','c.jpg')]}),own(pic('2'))]),
 broken:page([own({pk:'1',media_type:8,carousel_media:[pic('2','bad.jpg'),pic('4','c.jpg')]})].map(x=>(x.carousel_media[0].image_versions2.candidates=[{url:cdn('bad.jpg'),width:1,height:1}],x))),
 text:page([own({pk:'1',media_type:19,text_post_app_info:{share_info:{quoted_post:other}}})]),
 gated:page([],'0'),noaccess:page([]),
 evil:page([own({pk:'1',media_type:2,video_versions:[{url:'https://evil.example/cdninstagram.com/x.mp4',width:1,height:1},{url:'https://a.cdninstagram.com.evil.example/x.mp4',width:1,height:1}]})])
}
const at=k=>{const v=Array.isArray(SCN[k])?SCN[k][STATE.login?1:0]:SCN[k];return v==null?null:v.startsWith('file:')?readFile(FIX+v.slice(5)):v in P?P[v]:v}
class Request{
 constructor(url){this.url=url;log.requests.push(url)}
 async loadJSON(){
  if(this.url!=='https://api.github.com/repos/ChinshanKeh/OddGlue-Threads/releases/latest')throw Error('repo')
  this.response={statusCode:SCN.status||200}
  if(SCN.release==='never')return never()
  if(SCN.release==='offline')throw Error('offline')
  return SCN.release
 }
 async loadString(){
  if(!this.headers||!/Chrome/.test(this.headers['User-Agent'])||this.headers['Sec-Fetch-Mode']!=='navigate')throw Error('headers')
  const h=at('desk');if(h==='never')return never();if(h==='throw')throw Error('offline')
  await wait(5);this.response={statusCode:200,url:SCN.final||this.url};return h
 }
 async load(){
  await wait(5);const n=this.url.split('?')[0].split('/').pop()
  if(!this.url.includes('%7C'))throw Error('link was rewritten')
  this.response={statusCode:n==='bad.jpg'?403:200,mimeType:'image/jpeg'}
  if(SCN.sample&&n==='a.jpg')return {toBase64String:()=>SCN.sample}
  return {toBase64String:()=>b64([0xff,0xd8,0xff,0xe0,...[...n].map(c=>c.charCodeAt(0))])}
 }
}
class WebView{
 async loadURL(u){this.u=u;if(u.endsWith('/login'))return;const h=at('mob');if(h==='throw')throw Error('offline');if(h==='never')return never()}
 async evaluateJavaScript(js){
  const h=at('mob');if(h==='never')return never()
  const texts=[...h.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m=>({textContent:m[1]}))
  return new Function('document','location','return '+js)({querySelectorAll:()=>texts},{hostname:'www.threads.com',pathname:(SCN.final||this.u).split('?')[0].replace('https://www.threads.com','')})
 }
 async present(){log.presented++;STATE.login=!SCN.staysOut}
}
class Alert{
 addAction(){} addCancelAction(){}
 async presentAlert(){log.alerts.push(this.message);return SCN.cancel?-1:0}
}
