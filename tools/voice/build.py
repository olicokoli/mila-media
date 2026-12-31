import json,subprocess,sys,numpy as np,soundfile as sf
R='/home/claude/mila-media/'
gap=[.35,.15,.25,.55,1.3]
for v,out in(('af_heart','Mila_Voice_A'),('af_bella','Mila_Voice_B')):
    A=[];D=[]
    for i in range(5):
        a,sr=sf.read(f'{v}_{i}.wav');nz=np.where(abs(a)>.01)[0];a=a[max(0,nz[0]-600):nz[-1]+1800]
        lead=.12 if i==0 else .08
        n=round((lead+len(a)/sr+gap[i])*30);D.append(n/30);b=np.zeros(round(n/30*sr));s=int(lead*sr);b[s:s+len(a)]=a[:len(b)-s];A.append(b)
    sf.write(out+'.wav',np.concatenate(A),sr)
    im="../2027-01/india_src/24.jpg"
    def sc(i,z,f,l,b=None):
        d={"image":im,"sec":D[i],"zoom":z,"focus":f,"lines":l}
        if b:d["button"]=b
        return d
    S=[sc(0,[1.0,1.14],[.5,.1],[["THEY SAID I CAN'T LIFT",120,"white"],["100 KG OF RICE",165,"pink"]]),
    sc(1,[2.0,2.2],[0,.08],[["50 ON THIS SIDE",170,"white"]]),
    sc(2,[2.0,2.2],[1,.08],[["50 ON THAT SIDE",170,"white"]]),
    sc(3,[2.4,2.1],[.5,.08],[["CUTE.",230,"pink"]]),
    sc(4,[1.3,1.0],[.5,.1],[["COULD YOU",130,"white"],["DO IT?",190,"pink"]],"COMMENT YES OR NO")]
    c=R+'tools/voice_rice.json';json.dump({"scenes":S},open(c,'w'),indent=1)
    subprocess.run(['python3',R+'tools/reel.py',c,'/tmp/v.mp4'],check=True)
    subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/v.mp4','-i',out+'.wav','-af','highpass=f=80,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-15:TP=-1.5','-ar','48000','-c:v','copy','-c:a','aac','-b:a','160k','-shortest',out+'.mp4'],check=True)
    print(out,sum(D),subprocess.run(['ffmpeg','-i',out+'.mp4','-af','volumedetect','-vn','-f','null','-'],capture_output=True,text=True).stderr.split('mean_volume')[1][:60])
