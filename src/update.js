const current='__VERSION__', locale='__LANG__', product='OddGlue Threads'
const repo='ChinshanKeh/OddGlue-Threads'
const asset='OddGlue-Threads-'+locale+'.shortcut'
const preview={status:'offline',message:'',summary:product+' · '+current+'\n'+'Preview build'}
function version(s){
 const m=/^v?(\d{1,5})\.(\d{1,5})(?:\.(\d{1,5}))?(?:-rc\.(\d{1,5}))?$/.exec(s)
 if(!m)throw Error('version')
 return [+m[1],+m[2],+(m[3]||0),m[4]?+m[4]:Infinity]
}
function check(r){
 if(!r||r.draft||r.prerelease||/-/.test(r.tag_name))return preview
 const v=version(r.tag_name),c=version(current)
 const i=v.findIndex((x,j)=>x!==c[j])
 const newer=i>=0&&v[i]>c[i]
 if(!newer)return preview
 const languages=['EN','zh-TW','TH']
 if(!Array.isArray(r.assets))return preview
 const body=String(r.body||'')
 const sections={}
 for(const lang of languages){
  const filename='OddGlue-Threads-'+lang+'.shortcut'
  const matches=r.assets.filter(a=>a.name===filename)
  if(matches.length!==1||matches[0].state!=='uploaded'||!(matches[0].size>0))return preview
  const start='<!-- '+lang+' -->',end='<!-- /'+lang+' -->'
  const parts=body.split(start)
  if(parts.length!==2||body.split(end).length!==2||!parts[1].includes(end))return preview
  const text=parts[1].split(end)[0].trim()
  if(!text||text.includes('<!--'))return preview
  const content=text.replace(/^\s*\u69ff\u5c71\u5ba2\s*·\s*@ChinshanKeh\s*$/gm,'')
  const han=/[\u3400-\u9fff]/.test(content),thai=/[\u0e00-\u0e7f]/.test(content)
  if(han!==(lang==='zh-TW')||thai!==(lang==='TH')||(lang==='EN'&&!/[a-z]/i.test(content)))return preview
  sections[lang]=text
 }
 const notes=sections[locale]
 if(!notes)return preview
 const date=String(r.published_at||'').slice(0,10)
 if(!/^\d{4}-\d{2}-\d{2}$/.test(date)||new Date(date).toISOString().slice(0,10)!==date)return preview
 const message=[product,'','Current version'+'  '+current,'Latest version'+'  '+r.tag_name.replace(/^v/,''),'Release date'+'  '+date,'','What’s new',notes.slice(0,1400)||'New version available'].join('\n')
 return {status:'new',message,summary:product+' · '+current+'\n'+'New version available',url:'https://github.com/'+repo+'/releases/download/'+r.tag_name+'/'+asset}
}
async function runCheck(){
 try{
  const req=new Request('https://api.github.com/repos/'+repo+'/releases/latest')
  req.timeoutInterval=4
  req.headers={Accept:'application/vnd.github+json','User-Agent':'OddGlue-Threads'}
  let timer
  try{
   const r=await Promise.race([req.loadJSON(),new Promise(resolve=>{timer=Timer.schedule(4500,false,()=>resolve(null))})])
   if(!r||req.response?.statusCode!==200)return preview
   return check(r)
  }finally{if(timer)timer.invalidate()}
 }catch(_){return preview}
}
Script.setShortcutOutput(await runCheck())
Script.complete()
