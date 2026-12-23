# Runs the finished plists action by action: JavaScript in JavaScriptCore, the converter in dash with real ffmpeg.
import argparse,base64,json,os,plistlib,re,shutil,subprocess,sys,tempfile,threading,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
ap=argparse.ArgumentParser();ap.add_argument('--tools',required=True);ap.add_argument('--clips',required=True);ap.add_argument('--pages')
o=ap.parse_args();TOOLS=Path(o.tools).resolve();CLIPS=Path(o.clips).resolve();PAGES=Path(o.pages).resolve() if o.pages else None
JSC='/System/Library/Frameworks/JavaScriptCore.framework/Versions/A/Helpers/jsc'
LANGS=['EN','zh-TW','TH'];fails=[];lock=threading.Lock()
def ok(c,m):
    with lock:
        print(('PASS ' if c else 'FAIL ')+m,flush=True)
        if not c:fails.append(m)
plists={l:plistlib.loads((ROOT/'build'/('OddGlue Threads %s.plist'%l)).read_bytes()) for l in LANGS}
class Exit(Exception):pass
class File:
    def __init__(s,data,name):s.data=data;s.name=name
def plain(v):
    if v is None:return ''
    if isinstance(v,File):return v.data.decode()
    if isinstance(v,(dict,list)):return json.dumps(v,ensure_ascii=False)
    return str(v)
class Phone:
    def __init__(s,wf,scn):
        s.acts=wf['WFWorkflowActions'];s.scn=scn;s.state={'login':False};s.out={};s.vars={};s.photos=[];s.alerts=[];s.js=[];s.presented=0;s.events=[];s.opened=0;s.polls=0;s.got=[];s.curls=0;s.threads=[]
        s.box=Path(tempfile.mkdtemp(prefix='og'));s.home=s.box/'group';s.home.mkdir()
        for n,x in scn.get('files',{}).items():(s.home/n).write_text(x)
        b=s.box/'bin';b.mkdir()
        # Only commands that already worked in a-Shell mini on the phone exist here. No tr, date, sed or awk.
        for t in('dash','rm','grep','wc','cat','mv'):(b/t).symlink_to(shutil.which(t))
        (b/'ffmpeg').symlink_to(TOOLS/'ffmpeg');(b/'ffprobe').symlink_to(TOOLS/'ffprobe')
        if scn.get('noduration'):(b/'ffprobe').unlink();(b/'ffprobe').write_text('#!/bin/sh\ncase "$*" in *duration*) echo N/A;; *) exec "%s" "$@";; esac\n'%(TOOLS/'ffprobe'));(b/'ffprobe').chmod(0o755)
        if scn.get('oldffmpeg'):(b/'ffmpeg').unlink();(b/'ffmpeg').write_text('#!/bin/sh\ncase "$*" in *"-g 120"*) exit 1;; *) exec "%s" "$@";; esac\n'%(TOOLS/'ffmpeg'));(b/'ffmpeg').chmod(0o755)
        # curl serves the same clips by name; nothing here reaches the network.
        (b/'curl').write_text('#!/bin/sh\necho "$@" >> "%s/curl.log"\n%s\nwhile [ $# -gt 0 ]; do case $1 in -o) shift; out=$1;; https://*) u=$1;; esac; shift; done\nn=${u%%%%\\?*}; /bin/cp "%s/${n##*/}" "$out"\n'%(s.box,'exit 22' if scn.get('nocurl') else ':',CLIPS));(b/'curl').chmod(0o755)
        s.env=dict(PATH=str(b),HOME=str(s.box),LC_ALL='en_US.UTF-8')
    def val(s,v):
        if isinstance(v,dict) and 'WFSerializationType' in v:
            w=v['Value']
            if v['WFSerializationType']=='WFTextTokenString':
                b=w['string'].encode('utf-16-le');parts=[];pos=0
                for k,a in sorted(w['attachmentsByRange'].items(),key=lambda x:int(x[0][1:].split(',')[0])):
                    i=int(k[1:].split(',')[0])*2;assert b[i:i+2]==b'\xfc\xff';parts+=[b[pos:i].decode('utf-16-le'),plain(s.val(dict(WFSerializationType='x',Value=a)))];pos=i+2
                return ''.join(parts)+b[pos:].decode('utf-16-le')
            t=w['Type']
            if t=='ActionOutput':
                assert w['OutputUUID'] in s.out,'missing output '+w['OutputName'];return s.out[w['OutputUUID']]
            if t=='Variable':return s.vars.get(w['VariableName'])
            if t=='ExtensionInput':return s.scn.get('share')
            if t=='DeviceDetails':return s.scn.get('ios','26.2')
            raise AssertionError(t)
        return v
    def run(s):
        try:s.block(0,len(s.acts))
        except Exit:pass
        for t in s.threads:t.join()
        return s
    def span(s,i):
        g=s.acts[i]['WFWorkflowActionParameters']['GroupingIdentifier'];m=[i]
        for j in range(i+1,len(s.acts)):
            p=s.acts[j]['WFWorkflowActionParameters']
            if p.get('GroupingIdentifier')==g:
                m.append(j)
                if p['WFControlFlowMode']==2:return m
        raise AssertionError('open group')
    def test(s,p):
        v=s.val(p['WFInput']['Variable']);c=p['WFCondition']
        if c==100:return v not in(None,'',[])
        if c==0:return float(plain(v))<float(p['WFNumberValue'])
        w=plain(s.val(p['WFConditionalActionString']))
        return plain(v)==w if c==4 else {99:w in plain(v)}[c]
    def block(s,i,e):
        r=None
        while i<e:
            a=s.acts[i];k=a['WFWorkflowActionIdentifier'];p=a['WFWorkflowActionParameters'];n=k.replace('is.workflow.actions.','')
            if n=='conditional':
                m=s.span(i);els=m[1] if len(m)==3 else m[-1]
                r=s.block(i+1,els) if s.test(p) else s.block(els+1,m[-1]) if len(m)==3 else None
                s.out[s.acts[m[-1]]['WFWorkflowActionParameters']['UUID']]=r;i=m[-1]+1;continue
            if n=='choosefrommenu':
                m=s.span(i);s.events.append(p['WFMenuItems'])
                choice=s.scn.get('choice',1)
                s.block(m[1+choice]+1,m[2+choice]);i=m[-1]+1;continue
            if n in('repeat.each','repeat.count'):
                m=s.span(i)
                for x in(s.val(p['WFInput']) or []) if n=='repeat.each' else range(p['WFRepeatCount']):
                    if n=='repeat.each':s.vars['Repeat Item']=x
                    s.block(i+1,m[-1])
                i=m[-1]+1;continue
            r=s.act(n,p);s.out[p['UUID']]=r;i+=1
        return r
    def fetch(s,url):
        n=url.split('?')[0].split('/')[-1];s.got.append(n)
        assert re.match(r'https://scontent\.cdninstagram\.com/|https://[\w.-]+\.fbcdn\.net/',url) and '&amp;' not in url
        return File(b'<html>expired</html>' if n in s.scn.get('junk',()) else (CLIPS/n).read_bytes() if (CLIPS/n).exists() else n.encode(),n)
    def act(s,n,p):
        v=s.val
        if n in('comment','nothing'):return None
        if n=='gettext':return plain(v(p['WFTextActionText']))
        if n=='setvariable':s.vars[p['WFVariableName']]=v(p['WFInput']);return s.vars[p['WFVariableName']]
        if n=='getvalueforkey':d=v(p['WFInput']);return d.get(p['WFDictionaryKey']) if isinstance(d,dict) else None
        if n=='getclipboard':return s.scn.get('clip','')
        if n=='text.match':m=re.search(p['WFMatchTextPattern'],v(p['text']));return m[0] if m else None
        if n=='detect.text':return plain(v(p['WFInput']))
        if n=='delay':
            if s.threads:time.sleep(.15)
            return None
        if n=='base64encode':
            x=v(p['WFInput']);return base64.b64encode(plain(x).encode()).decode() if p['WFEncodeMode']=='Encode' else File(base64.b64decode(plain(x)),'data')
        if n=='setitemname':
            x=v(p['WFInput']);return File(x.data if isinstance(x,File) else plain(x).encode(),v(p['WFName']))
        if n=='downloadurl':return s.fetch(v(p['WFURL']))
        if n=='savetocameraroll':
            x=v(p['WFInput']);assert isinstance(x,File) and x.data;s.photos.append(x);return x
        if n=='showresult':s.events.append(v(p['Text']));return None
        if n=='openurl':s.events.append(v(p['WFInput']));return None
        if n=='alert':s.alerts.append(v(p['WFAlertActionMessage']));return None
        if n=='exit':raise Exit
        if n.startswith('dk.simonbs'):return s.scriptable(p)
        if n.endswith('PutFileIntent'):x=v(p['file']);(s.home/x.name).write_bytes(x.data);s.kb=int(x.data.split()[2]) if x.name.endswith('.job') else getattr(s,'kb',0);return None
        if n.endswith('GetFileIntent'):f=s.home/v(p['fileName']);return File(f.read_bytes(),f.name) if f.exists() else None
        if n.endswith('ExecuteCommandIntent'):return s.shell(v(p['command']),p['openWindow'])
        raise AssertionError('unknown action '+n)
    def shell(s,cmd,window):
        lines=cmd.split('\n');mode=s.scn.get('shell','run')
        if window=='default':
            assert len(lines)==3 and lines[0]=='hideKeyboard' and lines[2]=='open shortcuts://'
            assert re.fullmatch(r'dash oddglue\.sh og-[a-f0-9]{32}',lines[1])
            s.opened+=1;cmd=lines[1]
            mid=cmd.split()[2]
            def go():r=subprocess.run(['/bin/dash','-c',cmd],cwd=s.home,env=s.env,capture_output=True,timeout=60);s.noise=r.stdout+r.stderr
            if mode=='killed':(s.home/(mid+'.state')).write_text('work encode\n');(s.home/(mid+'.beat')).write_text('x')
            elif mode=='run':t=threading.Thread(target=go);t.start();s.threads.append(t)
            elif mode=='lost':go();(s.home/(mid+'.mp4')).unlink()
            return ''
        assert window=='close' and all(re.match(r'(cat|wc -c|rm -f) og-[0-9a-f]{32}\.',x) for x in lines),cmd
        if lines[0].startswith('cat'):s.polls+=1
        r=subprocess.run(['/bin/sh','-c',cmd],cwd=s.home,env=s.env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True);return r.stdout
    def scriptable(s,p):
        code=v=s.val(p.get('javaScript') or p['script']);s.js.append(p['OpenWhenRun'])
        if 'api.github.com' in code:
            s.events.append(('check',len(s.photos)))
            if 'release' not in s.scn:return {'status':'offline'}
        f=s.box/'t.js'
        f.write_text('const SCN=%s,FIX=%s,STATE=%s\n%s\n;(async()=>{\n%s\n})().then(()=>{print("OUT "+JSON.stringify({received,log,STATE}));quit()},e=>{print("ERR "+e+e.stack);quit()})'%(json.dumps(s.scn),json.dumps(str(PAGES or '')+'/'),json.dumps(s.state),(HERE/'harness.js').read_text(),code))
        r=subprocess.run([JSC,str(f)],capture_output=True,text=True,timeout=50);m=re.search(r'^OUT (.*)$',r.stdout,re.M)
        assert m,(r.stdout+r.stderr)[:600]
        d=json.loads(m[1]);s.state=d['STATE'];s.presented+=d['log']['presented'];s.alerts+=['LOGIN '+x for x in d['log']['alerts']];s.log=d['log']
        assert not d['log']['presented'] or p['OpenWhenRun'],'screen shown in background'
        return None if s.scn.get('mute') else d['received']
def media(f):
    t=tempfile.NamedTemporaryFile(suffix='.mp4');t.write(f.data);t.flush()
    d=json.loads(subprocess.run([TOOLS/'ffprobe','-v','error','-show_streams','-show_format','-of','json',t.name],capture_output=True,text=True).stdout or '{}')
    r={}
    for x in d.get('streams',[]):r.setdefault(x['codec_type'],x)
    v=r.get('video',{});return (v.get('codec_name'),v.get('width'),v.get('height'),r.get('audio',{}).get('codec_name')),v,float(d.get('format',{}).get('duration',0))
FULL=('h264',1080,1920,'aac');LOW=('h264',360,640,'aac')
URL='https://www.threads.com/@ms9.co/post/DfYYccSm-XE'
def S(photos,alerts=(),**scn):return dict(photos=photos,alerts=alerts,scn=dict(dict(share=URL,desk='hd',mob='gated'),**scn))
SC={
 'hd 1080p':S([FULL]),'hd, iOS 18':S([FULL],ios='18.6'),'from clipboard':S([FULL],share=None,clip='看這個 '+URL+'?xmt=1'),
 'after the failed build':S([FULL],files={'oddglue.busy':'x','oddglue.died':'x\nx\n','og-0123456789abcdef0123456789abcdef.plan':'x'}),
 'length unreadable (fail probe)':S([FULL],noduration=True),'older ffmpeg options':S([FULL],oldffmpeg=True),
 '8 s 1080p60':S([FULL],desk='long'),'8 s 29.97 fps':S([('h264',720,1280,'aac')],desk='ntsc'),
 'share link':S([FULL],share='https://www.threads.com/share/GHxJZkDVI',final=URL),'short link':S([FULL],share='https://www.threads.net/t/DfYYccSm-XE'),
 'HDR source kept':S([('hevc',1080,1920,'aac')],desk='pq'),'H.264 source copied':S([FULL],desk='avc'),'no sound track':S([('h264',1080,1920,None)],desk='silent'),
 'unknown colour':S([LOW],['lower','fail color'],desk='odd'),
 'photo':S(['a.jpg'],desk='photo'),
 'largest when size absent':S(['crop.jpg'],desk='noSize'),
 'exact across duplicate records':S(['a.jpg'],desk='duplicate'),
 'original fails then largest':S(['crop.jpg'],desk='nextBest'),'mixed carousel':S(['a.jpg',FULL,'c.jpg'],desk='mixed'),'one photo fails':S(['c.jpg'],['photoLost'],desk='broken'),
 'ready-made is as good':S([LOW],desk='same'),'no manifest':S([LOW],desk='plainonly'),'segmented manifest':S([LOW],desk='segmented'),
 'damaged download':S([FULL],junk=['sd1080.mp4','snd.m4a']),
 'conversion fails':S([LOW],['lower','fail video'],junk=['sd1080.mp4'],nocurl=True),
 'a-Shell never starts':S([LOW],['lower','No such file'],shell='mute'),'a-Shell interrupted':S([LOW],['lower','work encode'],shell='killed'),
 'done but file gone':S([LOW],['lower'],shell='lost'),
 'fails, nothing to fall back on':S([],['videoLost'],desk='noplain',shell='mute'),
 'sign in, then saved':S([FULL],['LOGIN signInFirst'],desk=['gated','hd']),'sign in, iOS 18':S([FULL],['LOGIN signInFirst'],desk=['gated','hd'],ios='18.6'),
 'sign in cancelled':S([],['LOGIN signInFirst'],desk='gated',cancel=True),'still signed out':S([],['LOGIN signInFirst','signInFirst'],desk='gated',staysOut=True),
 'account has no access':S([],['LOGIN noAccess','noAccess'],desk='noaccess',mob='noaccess'),
 'desktop page fails':S([LOW],[],desk='throw',mob='plainonly'),'desktop page hangs':S([LOW],[],desk='never',mob='plainonly',fast=True),
 'mobile page, photo':S(['a.jpg'],desk='gated',mob='photo'),
 'offline':S([],['network'],desk='throw',mob='throw'),'both pages hang':S([],['network'],desk='never',mob='never',fast=True),
 'text post with a quote':S([],['noMedia'],desk='text',mob='text'),'sent to another post':S([],['LOGIN noAccess','noAccess'],final='https://www.threads.com/@z/post/OTHERpost11',mob='noaccess'),
 'foreign hosts':S([],['noMedia'],desk='evil',mob='evil'),'no link':S([],['badLink'],share='hello https://example.com/post/abc'),'empty clipboard':S([],['badLink'],share=None),
 'lookalike host':S([],['badLink'],share='https://evilthreads.com/@a/post/DfYYccSm-XE'),
 'Scriptable silent':S([],['silent'],mute=True),
}
if PAGES:
    real='https://www.threads.com/@artha1335h3/post/DUdIwZsgduZ'
    SC['real desktop page']=S('real',share=real,desk='file:desk.html');SC['real mobile page']=S('realmob',[],share=real,desk='throw',mob='file:iphone.html')
    SC['real gated page']=S([],['LOGIN signInFirst'],desk='file:gated1.html',mob='file:gated1.html',cancel=True)
STR=json.loads((ROOT/'src/strings.json').read_text())
def expected(k,n):
    if k.startswith('LOGIN '):return 'LOGIN '+expected(k[6:],n)
    if k in STR:return re.split(r'\{',STR[k][n])[-1].split('}')[-1] if '{' in STR[k][n] else STR[k][n]
    return k
def scenario(name,lang='zh-TW'):
    t=time.time();x=SC[name];n=LANGS.index(lang);ph=None
    try:
        ph=Phone(plists[lang],x['scn']).run();bad=[];want=x['photos'];joined='\n'.join(ph.alerts)
        if want in('real','realmob'):
            if want=='real' and not('1200p' in joined):bad.append('no HD attempt')
            if not ph.photos:bad.append('nothing saved')
        else:
            got=[f.data[4:].decode() if f.data[:2]==b'\xff\xd8' else media(f)[0] for f in ph.photos]
            if got!=want:bad.append('saved %s'%got)
            for f in ph.photos:
                if f.data[:2]!=b'\xff\xd8' and not (7.9<media(f)[2]<8.2 if x['scn']['desk'] in('long','ntsc') else 2.8<media(f)[2]<3.3):bad.append('duration')
        if want!='real':
            for k in x['alerts']:
                if expected(k,n) not in joined:bad.append('missing message '+k)
            if not x['alerts'] and ph.alerts:bad.append('unexpected message')
        if len([a for a in ph.alerts if not a.startswith('LOGIN')])>1:bad.append('more than one alert')
        if re.search(r'SECRET|https?:|og-[0-9a-f]{8}',joined):bad.append('link or ID in message')
        if ph.polls>300 or name in('a-Shell never starts','a-Shell interrupted') and not 15<=ph.polls<=20:bad.append('polls %d'%ph.polls)
        if name=='HDR source kept' and [media(ph.photos[0])[1].get(k) for k in('pix_fmt','color_transfer','color_primaries')]!=['yuv420p10le','smpte2084','bt2020']:bad.append('HDR lost')
        if ph.opened and getattr(ph,'noise',b''):bad.append('text on the a-Shell screen')
        if name in('8 s 1080p60','8 s 29.97 fps'):bad+=ph_quality(ph,x['scn']['desk'])
        if name=='damaged download' and not(ph.box/'curl.log').exists():bad.append('no second fetch')
        if name in('hd 1080p','mixed carousel') and (ph.got[:2]!=['sd1080.mp4','snd.m4a'] or (ph.box/'curl.log').exists()):bad.append('wrong track %s'%ph.got)
        if name=='hd 1080p' and ph.kb!=20000:bad.append('bitrate %s'%ph.kb)
        if name in('ready-made is as good','no manifest','photo') and ph.opened:bad.append('opened a-Shell needlessly')
        left=[f.name for f in ph.home.iterdir() if f.name!='oddglue.sh']
        if left:bad.append('left behind %s'%left)
        if any(ph.js)!=any(a.startswith('LOGIN') for a in ph.alerts):bad.append('foreground flag')
        ok(not bad,'%-7s%-31s%5.1fs %s'%(lang,name,time.time()-t,'; '.join(bad)+(' | '+joined[:300] if bad else '')))
    except Exception as e:ok(False,'%s %s: %s %s'%(lang,name,type(e).__name__,str(e)[:500]))
    finally:
        if ph:shutil.rmtree(ph.box,ignore_errors=True)
def ph_quality(ph,desk):
    # Same frames, same order, no gap at the joins, and at least the bitrate of the source.
    src=CLIPS/('long60.mp4' if desk=='long' else 'ntsc.mp4');out=ph.box/'out.mp4';out.write_bytes(ph.photos[0].data);bad=[]
    def times(f):return [float(x) for x in subprocess.run([TOOLS/'ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',f],capture_output=True,text=True).stdout.replace(',','').split()]
    a,b=sorted(times(src)),sorted(times(out))
    if len(a)!=len(b):bad.append('frames %d -> %d'%(len(a),len(b)))
    elif max(abs((x-a[0])-(y-b[0])) for x,y in zip(a,b))>.02:bad.append('timing drift')
    r=subprocess.run([TOOLS/'ffmpeg','-v','info','-i',out,'-i',src,'-lavfi','[0:v]setpts=N[a];[1:v]setpts=N[b];[a][b]ssim','-f','null','-'],capture_output=True,text=True).stderr
    q=float(re.search(r'All:([\d.]+)',r)[1]);ratio=out.stat().st_size/src.stat().st_size
    print('     %s: %d frames, similarity %.3f, size %.1f -> %.1f MB'%(desk,len(b),q,src.stat().st_size/1e6,out.stat().st_size/1e6),flush=True)
    if q<.96:bad.append('similarity %.3f'%q)
    if ratio<2:bad.append('smaller than twice the source')
    return bad
def shape(v):
    if isinstance(v,dict):return {k:shape(x) for k,x in v.items() if k not in('attachmentsByRange',)}
    if isinstance(v,list):return [shape(x) for x in v]
    return '' if isinstance(v,str) and len(v)>40 else v
def structure():
    for l,w in plists.items():
        s=str(w);seen=set();good=True
        def refs(v):
            nonlocal good
            if isinstance(v,dict):
                if 'OutputUUID' in v and v['OutputUUID'] not in seen:good=False
                for x in v.values():refs(x)
            elif isinstance(v,list):
                for x in v:refs(x)
        for a in w['WFWorkflowActions']:
            p=a['WFWorkflowActionParameters'];refs(p);good&=p['UUID'] not in seen;seen.add(p['UUID'])
        ok(good and s.count('function tracksOf')==1,l+' structure: references resolve, one copy of the script')
        ok(not re.search(r'graphql|api/v1|doc_id|i\.instagram|vpcC|document\.cookie|\.cookies|console\.log|TODO|muse\.ai|ThreadDrop',s,re.I),l+' removed routes are gone, no cookie access or logging')
        ok('Threads HDR' not in s and w['WFWorkflowName']=='OddGlue Threads '+l and not w['WFWorkflowImportQuestions'],l+' new name, no import questions')
        c=w['WFWorkflowActions'][0]['WFWorkflowActionParameters']['WFCommentActionText']
        ok('HDR' not in c and all(x in c for x in('槿山客 · @ChinshanKeh','https://github.com/ChinshanKeh','Good tools shouldn’t be complicated or cost a fortune.','1080p')),l+' introduction: brand line, credit, no HDR')
    ids=[[a['WFWorkflowActionIdentifier'] for a in w['WFWorkflowActions']] for w in plists.values()];ok(ids[0]==ids[1]==ids[2],'three languages: identical action sequence')
    ok(all(len(v)==3 and all(v) and len({tuple(sorted(re.findall(r'\{\w+\}',x))) for x in v})==1 for v in STR.values()),'three languages: every message present with the same placeholders')
    docs={f:(ROOT/f).read_text() for f in('README.md','docs/routinehub.md','docs/release-notes.md','docs/annotation.md')}
    ok(all('Threads HDR' not in d and 'Threads-HDR' not in d for d in docs.values()),'documents: old name is gone')
    ok(all('HDR' not in docs[f] for f in docs if f!='README.md') and docs['README.md'].count('**')>0 and len(re.findall('HDR',docs['README.md']))<=6,'documents: HDR only in the README FAQ')
    ok(all(x in d for d in docs.values() for x in('Good tools shouldn’t be complicated or cost a fortune.','@ChinshanKeh')),'documents: brand line and credit')
    for f in ('src/oddglue.sh',):ok(subprocess.run(['/bin/dash','-n',ROOT/f]).returncode==0,f+' syntax')
if __name__=='__main__':
    t=time.time();structure();L=[(n,'zh-TW') for n in SC]+[(n,l) for l in('EN','TH') for n in('hd 1080p','mixed carousel','sign in, then saved','a-Shell interrupted','offline','one photo fails','length unreadable (fail probe)')]
    with ThreadPoolExecutor(6) as ex:list(ex.map(lambda a:scenario(*a),L))
    print('RESULT','FAIL %d'%len(fails) if fails else 'ALL PASS','%d scenario runs, %.0fs'%(len(L),time.time()-t));sys.exit(bool(fails))
