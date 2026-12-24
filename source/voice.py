# Records the landmark stories (game/assets/voice/<id>.mp3) with Supertonic 3 through sherpa-onnx.
# Model: github.com/k2-fsa/sherpa-onnx, release tts-models, sherpa-onnx-supertonic-3-tts-int8-2026-05-11, unpacked in /tmp/sup.
# stories.json: a list of "name. story" texts in the order of PLACES. Every sentence is checked by a speech recogniser
# (release asr-models, sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17, unpacked in /tmp/asr) and the clearest of four takes is kept.
import json,re,sys,os,numpy as np,soundfile as sf,sherpa_onnx as S,glob
D=glob.glob('/tmp/sup/*/')[0]
t=S.OfflineTts(S.OfflineTtsConfig(model=S.OfflineTtsModelConfig(supertonic=S.OfflineTtsSupertonicModelConfig(duration_predictor=D+'duration_predictor.int8.onnx',text_encoder=D+'text_encoder.int8.onnx',vector_estimator=D+'vector_estimator.int8.onnx',vocoder=D+'vocoder.int8.onnx',tts_json=D+'tts.json',unicode_indexer=D+'unicode_indexer.bin',voice_style=D+'voice.bin'),num_threads=4,provider='cpu')))
SINO='영일이삼사오육칠팔구'
def sino(n):
    if n==0:return '영'
    o='';u=['','만','억'];i=0
    while n:
        g=n%10000;n//=10000;s=''
        for p,w in((1000,'천'),(100,'백'),(10,'십'),(1,'')):
            d=g//p%10
            if d:s+=(SINO[d] if d>1 or p==1 else '')+w
        if g:o=(('' if (g==1 and i==1) else s)+u[i]+(' ' if o else ''))+o
        i+=1
    return o
TENS=['','열','스물','서른','마흔','쉰','예순','일흔','여든','아흔'];ONE=['','한','두','세','네','다섯','여섯','일곱','여덟','아홉']
def nat(n):
    if n>=100:return sino(n//100*100)+nat(n%100)
    if n==20:return '스무'
    return TENS[n//10]+ONE[n%10]
def norm(s):
    s=s.replace('플랫아이언','플랫 아이언').replace('구겐하임','구겐 하임').replace('9/11','구일일').replace('2,983명','이천구백팔십삼 명')
    s=re.sub(r'(\d),(\d{3})',r'\1\2',s).replace('46m','사십육 미터').replace('2m','이 미터').replace('6천 석','육천 석').replace('54번 부두','오십사번 부두')
    s=re.sub(r'12월','십이월',s)
    s=re.sub(r'(\d+)(개|마리)',lambda m:nat(int(m[1]))+' '+m[2],s)
    s=re.sub(r'(\d+)(년|층|세기|번가|차|대|피트|주년|석|톤|일|번)',lambda m:sino(int(m[1]))+(' ' if m[2] in('피트',) else '')+m[2],s)
    assert not re.search(r'\d',s),s
    return s
def say(x,sid,speed=1.05,steps=12):
    c=S.GenerationConfig();c.sid=sid;c.num_steps=steps;c.speed=speed;c.extra['lang']='ko';a=t.generate(x,c);return np.array(a.samples,dtype=np.float32),a.sample_rate
def trim(a,sr):
    i=np.where(np.abs(a)>.008)[0];return a[max(0,i[0]-int(.04*sr)):i[-1]+int(.09*sr)]
def story(txt,sid,speed=1.05):
    P=re.split(r'(?<=\.)\s+',norm(txt));o=[];
    for i,p in enumerate(P):
        a,sr=say(p,sid,speed);o+=[trim(a,sr),np.zeros(int((.35 if i==0 else .28)*sr),np.float32)]
    a=np.concatenate(o[:-1]);r=np.sqrt(np.mean(a[np.abs(a)>.01]**2));return np.clip(a*min(.12/r,.95/np.abs(a).max()),-1,1),sr
import glob
AD=glob.glob('/tmp/asr/*/')[0]
R=S.OfflineRecognizer.from_sense_voice(model=AD+'model.int8.onnx',tokens=AD+'tokens.txt',language='ko',use_itn=False,num_threads=4)
def hear(a,sr):
    s=R.create_stream();s.accept_waveform(sr,a);R.decode_stream(s);return s.result.text
def cl(s):return re.sub(r'[^가-힣]','',s)
def cer(a,b):
    a,b=cl(a),cl(b);d=list(range(len(b)+1))
    for i,x in enumerate(a):
        p=d[:];d[0]=i+1
        for j,y in enumerate(b):d[j+1]=min(p[j+1]+1,d[j]+1,p[j]+(x!=y))
    return d[-1]/len(a)
def dn(h):
    h=h.replace('9/11','구일일').replace('2,983명','이천구백팔십삼 명');h=re.sub(r'(\d),(\d{3})',r'\1\2',h).replace('46m','사십육 미터').replace('2m','이 미터')
    h=re.sub(r'(\d+) ?(개|마리)',lambda m:nat(int(m[1]))+m[2],h);h=h.replace('6천','육천');return re.sub(r'\d+',lambda m:sino(int(m[0])),h)
import subprocess
T=json.load(open('stories.json'));out='game/assets/voice/';os.makedirs(out,exist_ok=True);tot=[]
for i,x in enumerate(T):
    if len(sys.argv)>1 and str(i) not in sys.argv[1:]:continue
    o=[];rep=[]
    for k,p in enumerate(re.split(r'(?<=\.)\s+',norm(x))):
        best=None
        for n in range(4):
            a,sr=say(p,0,1.05,12+n*2);a=trim(a,sr);h=hear(np.concatenate([np.zeros(4000,np.float32),a,np.zeros(4000,np.float32)]),sr);c=cer(p,dn(h))
            if best is None or c<best[0]:best=(c,a,h)
            if c==0:break
        o+=[best[1],np.zeros(int((.35 if k==0 else .28)*sr),np.float32)]
        if best[0]>.06:rep.append(f'{best[0]:.2f} {p} => {best[2]}')
    a=np.concatenate(o[:-1]);r=np.sqrt(np.mean(a[np.abs(a)>.01]**2));a=np.clip(a*min(.13/r,.95/np.abs(a).max()),-1,1)
    sf.write('/tmp/v.wav',a,sr);subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/v.wav','-ar','24000','-ac','1','-b:a','48k','-map_metadata','-1',f'{out}{i}.mp3'],check=True)
    tot.append(len(a)/sr);print('##',i,round(tot[-1],1),' | '.join(rep),flush=True)
print('## max',max(tot),'min',min(tot),'avg',sum(tot)/len(tot))
