import json,subprocess,numpy as np,soundfile as sf
from hype import k,V,SR,R,boom,bell,riser
W="white";P="pink"
def make(out,shots):
    A=[];S=[];ev=[];T=0
    for txt,n,sp,pit,gap,z,f,lines,btn,prog,fx in shots:
        a,sr=k.create(txt,voice=V,speed=sp,lang='en-us');nz=np.where(abs(a)>.012)[0];a=a[max(0,nz[0]-300):nz[-1]+1200]
        a=np.interp(np.arange(0,len(a)-1,pit*sr/SR),np.arange(len(a)),a);a=np.tanh(a/np.abs(a).max()*1.9)*.62
        m=round((.05+len(a)/SR+gap)*30);b=np.zeros(int(m/30*SR));s=int(.05*SR);b[s:s+len(a)]=a[:len(b)-s];A.append(b)
        for q in fx.split():ev.append((T,q))
        T+=m/30;d={"image":"../2027-01/story/Story_%02d.jpg"%n,"sec":m/30,"zoom":z,"focus":f,"lines":lines}
        if btn:d["button"]=btn
        if prog:d["progress"]=[prog,4]
        S.append(d)
    x=np.concatenate(A+[np.zeros(SR*2)])
    for t,q in ev:
        e={'boom':boom,'bell':bell}[q]();s=int(t*SR);x[s:s+len(e)]+=e[:len(x)-s]*.5
    sf.write('/tmp/g.wav',x[:int(T*SR)]/1.4,SR);c=R+f'tools/{out}.json';json.dump({"scenes":S},open(c,'w'),indent=1)
    subprocess.run(['python3',R+'tools/reel.py',c,'/tmp/v.mp4'],check=True)
    subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/v.mp4','-i','/tmp/g.wav','-af','highpass=f=40,equalizer=f=3000:t=q:w=1:g=3,acompressor=threshold=-20dB:ratio=4:attack=4:release=90,aecho=0.9:0.45:80|150:0.14|0.08,loudnorm=I=-13:TP=-1.2','-ar','48000','-c:v','copy','-c:a','aac','-b:a','192k','-shortest',out+'.mp4'],check=True);print(out,round(T,1),[round(s['sec'],1) for s in S])
make('Mila_Gym_Plan_Voice',[
("Your twenty twenty-seven gym plan! Be HONEST!",15,1.2,1.0,.15,[1.2,1.34],[.6,.12],[["YOUR 2027",150,W],["GYM PLAN",180,P]],None,0,'boom bell'),
("Week one! UNSTOPPABLE!",2,1.15,1.03,.3,[1.0,1.14],[.5,.2],[["WEEK 1",100,P],["UNSTOPPABLE",170,W]],None,1,'boom'),
("Week two! EVERYTHING hurts!",3,1.15,1.0,.3,[1.16,1.02],[.55,.3],[["WEEK 2",100,P],["EVERYTHING HURTS",150,W]],None,2,'boom'),
("Week three! Just resting? SURE!",4,1.12,.98,.3,[1.0,1.12],[.5,.2],[["WEEK 3",100,P],["\"JUST RESTING\"",160,W]],None,3,'boom'),
("Week four! Is ANYBODY still here?!",6,1.15,1.04,.25,[1.05,1.25],[.5,.2],[["WEEK 4",100,P],["ANYBODY HERE?!",170,W]],None,4,'boom'),
("Only MILA!",12,1.15,1.06,.3,[1.0,1.2],[.5,.25],[["ONLY MILA!",210,P]],None,0,'boom bell'),
("Which week do YOU disappear?! Comment NOW!",5,1.18,1.04,.9,[1.12,1.26],[.5,.15],[["WHICH WEEK DO",130,W],["YOU DISAPPEAR?",165,P]],"COMMENT 1, 2, 3 OR 4",0,'boom')])
