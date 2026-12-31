import json,subprocess,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
R='/home/claude/mila-media/'
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
L=["Ladies and gentlemen! It's Mila... versus the wrestler!","Look at his face! He is not playing around!","But wait! She's smiling?!","Hands locked! Three! Two! One!","Who takes it?! Her... or him?!"]
gap=[.2,.12,.2,.3,1.2]
bl=k.get_voice_style
for name,style,sp,pitch in(('Kommentator_1',bl('am_fenrir')*.6+bl('am_michael')*.4,1.12,1.0),('Kommentator_2',bl('am_puck')*.6+bl('am_adam')*.4,1.15,.96)):
    A=[];D=[]
    for i,t in enumerate(L):
        a,sr=k.create(t,voice=style.astype(np.float32),speed=sp,lang='en-us');nz=np.where(abs(a)>.01)[0];a=a[max(0,nz[0]-400):nz[-1]+1500]
        if pitch!=1: a=np.interp(np.arange(0,len(a),pitch),np.arange(len(a)),a)
        n=round((.08+len(a)/sr+gap[i])*30);D.append(n/30);b=np.zeros(round(n/30*sr));s=int(.08*sr);b[s:s+len(a)]=a[:len(b)-s];A.append(b)
    sf.write(name+'.wav',np.concatenate(A),sr)
    def sc(i,z,f,l,b=None):
        d={"image":"../2027-01/india_src/22.jpg","sec":D[i],"zoom":z,"focus":f,"lines":l}
        if b:d["button"]=b
        return d
    S=[sc(0,[1.0,1.2],[.6,.2],[["MILA",190,"pink"],["VS. THE WRESTLER",150,"white"]]),
    sc(1,[2.0,2.35],[1,.1],[["HE'S NOT PLAYING",165,"white"]]),
    sc(2,[2.3,2.0],[.35,.12],[["SHE'S SMILING?!",175,"pink"]]),
    sc(3,[1.9,2.6],[.75,.4],[["3... 2... 1...",190,"white"]]),
    sc(4,[1.3,1.0],[.6,.2],[["WHO",130,"white"],["TAKES IT?",180,"pink"]],"HER OR HIM?")]
    c=R+'tools/ring_wrestler.json';json.dump({"scenes":S},open(c,'w'),indent=1)
    subprocess.run(['python3',R+'tools/reel.py',c,'/tmp/v.mp4'],check=True)
    subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/v.mp4','-i',name+'.wav','-af','highpass=f=110,equalizer=f=2800:t=q:w=1:g=4,acompressor=threshold=-22dB:ratio=6:attack=3:release=80:makeup=3,aecho=0.9:0.5:70|140|230:0.18|0.11|0.06,loudnorm=I=-14:TP=-1.5','-ar','48000','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','Mila_'+name+'.mp4'],check=True)
    print(name,round(sum(D),1),[round(x,1) for x in D])
