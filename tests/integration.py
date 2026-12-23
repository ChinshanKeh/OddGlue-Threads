from verify import *
labels=json.loads((ROOT/'src/update-strings.json').read_text())
notes=(ROOT/'docs/release-notes.md').read_text()
base='https://github.com/ChinshanKeh/OddGlue-Threads/releases/download/v1.0/'
names=['OddGlue-Threads-'+l+'.shortcut' for l in LANGS]
release=dict(tag_name='v1.0',published_at='2026-12-24T00:00:00Z',body=notes,assets=[dict(name=n,state='uploaded',size=50000) for n in names])
for i,l in enumerate(LANGS):
 wf=plists[l]
 for a in wf['WFWorkflowActions']:
  k=a['WFWorkflowActionIdentifier'];p=a['WFWorkflowActionParameters']
  if 'a-Shell' in k:assert not p['ShowWhenRun'] and not p['OpenWhenRun'] 
 assert str(wf).count('open shortcuts://')==1
 assert [a['WFWorkflowActionParameters']['openWindow'] for a in wf['WFWorkflowActions'] if a['WFWorkflowActionIdentifier'].endswith('ExecuteCommandIntent')]==['default','close','close']
 for kind,r,c,st in [('update',release,0,200),('later',release,1,200),('old',dict(release,tag_name='v0.9'),1,200),('offline','offline',1,200),('404',{},1,404),('timeout','never',1,200)]:
  scn=dict(share=URL,desk='photo',release=r,choice=c,status=st,fast=True,ios='18.6' if kind=='later' else '26.2')
  if l=='zh-TW' and kind=='404':scn.update(desk='hd')
  ph=Phone(wf,scn)
  try:
   ph.run()
   assert ph.photos and not ph.alerts and not any(ph.js) and ph.events[0]==('check',1),(l,kind,ph.alerts,ph.events)
   if scn['desk']=='hd':
    assert ph.kb==20000 and media(ph.photos[0])[0]==FULL and not ph.noise and ph.polls>0 and ph.opened==1
    print('PASS 1080x1920 with AAC, requested 20000k, default + return, saved before 404')
   if kind in ('update','later'):
    msg,menu=ph.events[1:3]
    assert all(labels[x][i] in msg for x in ('Current version','Latest version','Release date','What’s new'))
    assert all(x in msg for x in ['1.0.0-rc.28','2026-12-24','1.0'])
    assert menu==[labels[x][i] for x in ('Update','Not now')]
    for lang in LANGS:
     part=notes.split('<!-- '+lang+' -->')[1].split('<!-- /'+lang+' -->')[0].strip()
     assert (part in msg)==(l==lang)
    assert ph.events[3:]==([base+names[i]] if c==0 else [])
   else:assert len(ph.events)==1,ph.events
   print('PASS',l,kind)
  finally:shutil.rmtree(ph.box,ignore_errors=True)
