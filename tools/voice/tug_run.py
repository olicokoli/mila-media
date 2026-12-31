import json,subprocess,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
R='/home/claude/mila-media/'
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
L=["Here we go! Mila and five giants, on one rope!","The boys are struggling! Look at those faces!","And Mila? Not even sweating!","But hold on... what is pulling back?!","Who is on the other end?! Drop your guess!"]
gap=[.2,.12,.2,.3,1.2]
bl=k.get_voice_style
for name,style,sp,pitch in (('Tauziehen',bl('am_puck')*.6+bl('am_adam')*.4,1.15,.96),):
    A=[];D=[]
    for i,t in enumerate(L):
        a,sr=k.create(t,voice=style.astype(np.float32),speed=sp,lang='en-us');nz=np.where(abs(a)>.01)[0];a=a[max(0,nz[0]-400):nz[-1]+1500]
        if pitch!=1: a=np.interp(np.arange(0,len(a),pitch),np.arange(len(a)),a)
        n=round((.08+len(a)/sr+gap[i])*30);D.append(n/30);b=np.zeros(round(n/30*sr));s=int(.08*sr);b[s:s+len(a)]=a[:len(b)-s];A.append(b)
    sf.write(name+'.wav',np.concatenate(A),sr)
    def sc(i,z,f,l,b=None):
        d={"image":"../2027-01/india_src/23.jpg","sec":D[i],"zoom":z,"focus":f,"lines":l}
        if b:d["button"]=b
        return d
    S=[sc(0,[1.0,1.18],[.6,.2],[["MILA + 5 MEN",165,"white"],["ON ONE ROPE",165,"pink"]]),
    sc(1,[2.1,2.4],[.95,.12],[["THEY STRUGGLE",175,"white"]]),
    sc(2,[2.3,2.0],[.3,.12],[["SHE DOESN'T",180,"pink"]]),
    sc(3,[1.8,2.4],[0,.75],[["BUT WAIT...",180,"white"]]),
    sc(4,[1.25,1.0],[.4,.2],[["WHO'S ON",140,"white"],["THE OTHER END?",170,"pink"]],"DROP YOUR GUESS")]
    c=R+'tools/ring_tug.json';json.dump({"scenes":S},open(c,'w'),indent=1)
    subprocess.run(['python3',R+'tools/reel.py',c,'/tmp/v.mp4'],check=True)
    subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/v.mp4','-i',name+'.wav','-af','highpass=f=110,equalizer=f=2800:t=q:w=1:g=4,acompressor=threshold=-22dB:ratio=6:attack=3:release=80:makeup=3,aecho=0.9:0.5:70|140|230:0.18|0.11|0.06,loudnorm=I=-14:TP=-1.5','-ar','48000','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','Mila_'+name+'.mp4'],check=True)
    print(name,round(sum(D),1),[round(x,1) for x in D])
