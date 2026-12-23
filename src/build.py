# Builds the unsigned OddGlue Threads shortcuts. Usage: python3 build.py [EN zh-TW TH]
import json,plistlib,re,sys,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parent
VERSION='1.0.0'
LANGS=['EN','zh-TW','TH']
STRINGS=json.loads((ROOT/'strings.json').read_text())
W='is.workflow.actions.';SHELL='AsheKube.app.a-Shell-mini.';APP='dk.simonbs.Scriptable'
IDLE=15     # polls without any progress before giving up, two seconds or more each
POLLS=300
actions=[]
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'OddGlueThreads/%d%s'%(len(actions),k))).upper()
def var(**v):return dict(WFSerializationType='WFTextTokenAttachment',Value=v)
def token(*parts):
    s='';ranges={}
    for p in parts:
        if isinstance(p,str):s+=p
        else:
            ranges['{%d, 1}'%(len(s.encode('utf-16-le'))//2)]=p['Value'];s+='\ufffc'
    return dict(WFSerializationType='WFTextTokenString',Value=dict(string=s,attachmentsByRange=ranges))
def add(k,name='Result',**p):
    i=uid(k);actions.append(dict(WFWorkflowActionIdentifier=k,WFWorkflowActionParameters=dict(UUID=i,**p)))
    return var(Type='ActionOutput',OutputUUID=i,OutputName=name)
def act(k,name='Result',**p):return add(W+k,name,**p)
def text(*p):return act('gettext','Text',WFTextActionText=token(*p))
def bind(k,v):
    act('setvariable',WFVariableName=k,WFInput=v);return var(Type='Variable',VariableName=k)
def key(d,k):return act('getvalueforkey','Dictionary Value',WFDictionaryKey=k,WFInput=d)
def start(k,**p):
    g=(k,uid('group'));act(k,GroupingIdentifier=g[1],WFControlFlowMode=0,**p);return g
def otherwise(g):act(g[0],GroupingIdentifier=g[1],WFControlFlowMode=1)
def end(g,name='Result'):return act(g[0],name,GroupingIdentifier=g[1],WFControlFlowMode=2)
IS,CONTAINS,ANY,LESS=4,99,100,0
def when(v,value=None,how=IS):
    rule=dict(WFCondition=ANY) if value is None else dict(WFCondition=how,WFConditionalActionString=value)
    return start('conditional',WFInput=dict(Type='Variable',Variable=v),**rule)
def alert(*p):act('alert',WFAlertActionTitle='OddGlue Threads',WFAlertActionMessage=token(*p),WFAlertActionCancelButtonShown=False)
def squeeze(js):
    # Drops indentation and whole-line comments. The script has no multi-line strings.
    assert '`' not in js
    return '\n'.join(s for s in (x.strip() for x in js.splitlines()) if s and not s.startswith('//'))
def scriptable(job,payload,screen=False):
    # Every call shares the single copy of the script held in OGCode.
    enc=act('base64encode','Base64 Encoded',WFInput=text(job+'\n',payload),WFEncodeMode='Encode',WFBase64LineBreakMode='None')
    code=token("const ogInput=Data.fromBase64String('",enc,"').toRawString()\n",CODE)
    return run_script(code,screen,enc)
def run_script(code,screen,enc):
    def run(name,**p):
        add(APP+'.'+name,AppIntentDescriptor=dict(TeamIdentifier='8NQFWJHC63',BundleIdentifier=APP,AppIntentIdentifier=name,Name='Scriptable'),ShowWhenRun=False,OpenWhenRun=screen,**p)
    g=start('conditional',WFInput=dict(Type='Variable',Variable=IOS),WFCondition=LESS,WFNumberValue='26')
    run('RunScriptInlineIntent',script=code,parameter=[],**(dict(runInApp=True) if screen else {}))
    otherwise(g)
    run('UnifiedRunScriptIntent',source='javaScript',javaScript=code,**(dict(inputType='none') if screen or enc is None else dict(text=enc)))
    return end(g,'If Result')
def shell(*cmd,window='close'):
    return add(SHELL+'ExecuteCommandIntent','Execute Command Result',command=token(text(*cmd)),openWindow=window,keepGoing=True,OpenWhenRun=False,ShowWhenRun=False)
def put(v,*name):
    named=act('setitemname','Renamed Item',WFInput=v,WFName=token(*name),WFDontIncludeFileExtension=True)
    add(SHELL+'PutFileIntent',file=named,overwrite=True,OpenWhenRun=False,ShowWhenRun=False)
def download(url):return act('downloadurl','Contents of URL',WFURL=token(url),WFHTTPMethod='GET')
def save(v):act('savetocameraroll','Saved Photo Media',WFInput=v,WFCameraRollSelectedGroup='Recents')
def note(*p):
    bind('OGNote',text(var(Type='Variable',VariableName='OGNote'),*p,'\n'));bind('OGHasNote',text('yes'))
def photo(item,mid):
    got=scriptable('photo',key(item,'photos'))
    ok=when(text(key(got,'state')),'ok')
    raw=act('base64encode','Base64 Decoded',WFInput=key(got,'buffer'),WFEncodeMode='Decode',WFBase64LineBreakMode='None')
    save(act('setitemname','Renamed Item',WFInput=raw,WFName=token(mid,'.',key(got,'ext')),WFDontIncludeFileExtension=True))
    otherwise(ok);note(key(item,'lost'));end(ok)
def video(item,mid):
    saved=bind('OGSaved',text('no'));why=bind('OGWhy',text(''))
    hd=text(key(item,'hd'))
    g=when(hd,'yes')
    put(text((ROOT/'oddglue.sh').read_text()),'oddglue.sh')
    put(download(key(item,'video')),mid,'.src.mp4')
    s=when(text(key(item,'hasAudio')),'yes');put(download(key(item,'audio')),mid,'.snd.m4a');end(s)
    put(text(key(item,'job')),mid,'.job')
    # Only this long job needs the foreground. Return even on conversion failure.
    shell('hideKeyboard\ndash oddglue.sh ',mid,'\nopen shortcuts://',window='default')
    state=bind('OGState',text('wait'));last=bind('OGLast',text('none'));idle=bind('OGIdle',text('i'))
    loop=start('repeat.count',WFRepeatCount=POLLS)
    waiting=when(state,'wait')
    now=bind('OGNow',act('detect.text','Text',WFInput=shell('cat ',mid,'.state\nwc -c ',mid,'.src.mp4 ',mid,'.beat')))
    a=when(now,'done',CONTAINS);bind('OGState',text('done'));otherwise(a)
    b=when(now,'fail',CONTAINS);bind('OGState',text('fail'));otherwise(b)
    c=when(now,token(last));bind('OGIdle',text(idle,'x'))
    d=when(idle,'i'+'x'*IDLE);bind('OGState',text('stalled'));end(d)
    otherwise(c);bind('OGIdle',text('i'));bind('OGLast',now);end(c)
    pending=when(state,'wait');act('delay',WFDelayTime=2);end(pending)
    end(b);end(a);end(waiting);end(loop)
    good=when(state,'done')
    def fetch(copy):
        out=add(SHELL+'GetFileIntent','File',fileName=token(mid,'.mp4'),copyFile=copy,errorIfNotFound=False,OpenWhenRun=False,ShowWhenRun=False)
        there=when(out);save(out);bind('OGSaved',text('yes'));end(there)
    # Large files are handed over by reference, because a copy has to fit in memory.
    big=when(now,'large',CONTAINS);fetch(False);otherwise(big);fetch(True);end(big)
    otherwise(good)
    bind('OGWhy',text(' [a-Shell: ',act('text.match','Matches',text=token(now),WFMatchTextPattern=r'(?:work|fail) \w+|No such file'),']'))
    end(good)
    shell('rm -f',*[p for ext in ('src.mp4','snd.m4a','part.mp4','mp4','job','info','log','beat','state') for p in (' ',mid,'.'+ext)])
    end(g)
    # Never leave empty-handed: keep the ready-made version when the conversion did not work out.
    g=when(saved,'no')
    p=when(text(key(item,'hasPlain')),'yes');save(download(key(item,'plain')))
    h=when(hd,'yes');note(key(item,'lower'),why);end(h)
    otherwise(p);note(key(item,'lost'),why);end(p)
    end(g)
def check_update(lang):
    # RC2 stable release and language checks. Only run after the save loop.
    labels=json.loads((ROOT/'update-strings.json').read_text())
    def loc(k): return labels[k][LANGS.index(lang)]
    js=(ROOT/'update.js').read_text().replace('__VERSION__',VERSION).replace('__LANG__',lang)
    for k in labels:js=js.replace(repr(k),json.dumps(loc(k),ensure_ascii=False))
    ref=text(js)
    info=run_script(token(ref),False,None)
    populated=when(info)
    newer=when(text(key(info,'status')),'new')
    act('showresult',Text=token(key(info,'message')))
    labels2=[loc('Update'),loc('Not now')]
    menu=start('choosefrommenu',WFMenuPrompt=loc('Update OddGlue Threads?'),WFMenuItems=labels2)
    for i,label in enumerate(labels2):
        act('choosefrommenu',GroupingIdentifier=menu[1],WFControlFlowMode=1,WFMenuItemTitle=label)
        if i==0:act('openurl',WFInput=key(info,'url'))
        else:act('nothing')
    end(menu);end(newer);end(populated)
def build(lang):
    global CODE,IOS
    n=LANGS.index(lang);T={k:v[n] for k,v in STRINGS.items()};actions.clear()
    about=(ROOT.parent/'docs/annotation.md').read_text().split('\n## ')[1+n].split('\n',1)[1].strip()
    act('comment',WFCommentActionText=about.replace("OddGlue Threads 1.0","OddGlue Threads "+VERSION))
    inp=var(Type='ExtensionInput')
    g=when(inp);bind('OGSource',text(inp));otherwise(g);bind('OGSource',text(act('getclipboard','Clipboard')));end(g)
    src=var(Type='Variable',VariableName='OGSource')
    device=var(Type='DeviceDetails',Aggrandizements=[dict(Type='WFPropertyVariableAggrandizement',PropertyName='System Version')])
    IOS=bind('OGiOS',act('text.match','Matches',text=token(device),WFMatchTextPattern=r'^\d+'))
    IOS['Value']['Aggrandizements']=[dict(Type='WFCoercionVariableAggrandizement',CoercionItemClass='WFNumberContentItem')]
    # threads-dl is MIT licensed: its notice travels with the parser.
    head='/* OddGlue Threads '+VERSION+' · MIT · github.com/ChinshanKeh\nParser based on threads-dl · github.com/StarkDroid/threads-dl\n'+(ROOT.parent/'licenses/threads-dl-MIT.txt').read_text().strip()+' */\n'
    CODE=bind('OGCode',text(head+'const T='+json.dumps({k:v for k,v in T.items() if k!='silent'},ensure_ascii=False,separators=(',',':'))+'\n'+squeeze((ROOT/'oddglue.js').read_text())))
    info=bind('OGInfo',scriptable('post',src))
    g=when(text(key(info,'state')),'login')
    back=scriptable('login',key(info,'message'),screen=True)
    s=when(text(key(back,'state')),'stop');act('exit');end(s)
    bind('OGInfo',scriptable('post',src))
    end(g)
    g=when(text(key(info,'state')),'ready');act('nothing');otherwise(g)
    message=key(info,'message')
    s=when(message);alert(message);otherwise(s);alert(T['silent']);end(s)
    act('exit');end(g)
    remark=bind('OGNote',text(key(info,'note')));has=bind('OGHasNote',text(key(info,'hasNote')))
    loop=start('repeat.each',WFInput=key(info,'items'))
    item=bind('OGItem',var(Type='Variable',VariableName='Repeat Item'))
    mid=bind('OGID',text(key(item,'id')))
    g=when(text(key(item,'type')),'image');photo(item,mid);otherwise(g);video(item,mid);end(g)
    end(loop)
    g=when(has,'yes');alert(remark);end(g)
    check_update(lang)
    name='OddGlue Threads '+lang
    out=ROOT.parent/'build';out.mkdir(exist_ok=True)
    (out/(name+'.plist')).write_bytes(plistlib.dumps(dict(WFWorkflowName=name,WFWorkflowActions=actions,WFWorkflowTypes=['ActionExtension'],
        WFWorkflowInputContentItemClasses=['WFStringContentItem','WFURLContentItem'],
        WFWorkflowIcon=dict(WFWorkflowIconStartColor=4282601983,WFWorkflowIconGlyphNumber=59511),
        WFWorkflowMinimumClientVersion=900,WFWorkflowMinimumClientVersionString='900',WFWorkflowImportQuestions=[])))
    print(name,len(actions),'actions')
if __name__=='__main__':
    for lang in sys.argv[1:] or LANGS:build(lang)
