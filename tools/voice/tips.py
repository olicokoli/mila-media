"""Mila-voice tip/fact reels. Each phrase = own shot."""
import json,subprocess,numpy as np,soundfile as sf
from hype import k,SR,R,boom
HV=k.get_voice_style('af_heart');W="white";P="pink"
def make(out,shots):
    A=[];S=[];ev=[];T=0
    for txt,img,sp,gap,z,f,lines,btn,hit in shots:
        a,sr=k.create(txt,voice=HV,speed=sp,lang='en-us');nz=np.where(abs(a)>.01)[0];a=a[max(0,nz[0]-400):nz[-1]+1500]
        a=np.interp(np.arange(0,len(a)-1,sr/SR),np.arange(len(a)),a);a=a/np.abs(a).max()*.6
        n=round((.05+len(a)/SR+gap)*30);b=np.zeros(int(n/30*SR));s=int(.05*SR);b[s:s+len(a)]=a[:len(b)-s];A.append(b)
        if hit:ev.append(T)
        T+=n/30;d={"image":"../2027-01/"+img,"sec":n/30,"zoom":z,"focus":f,"lines":lines}
        if btn:d["button"]=btn
        S.append(d)
    m=np.concatenate(A+[np.zeros(SR)])
    for t in ev:x=boom();s=int(t*SR);m[s:s+len(x)]+=x*.3
    sf.write('/tmp/t.wav',m[:int(T*SR)]/1.3,SR);c=R+f'tools/{out}.json';json.dump({"scenes":S},open(c,'w'),indent=1)
    subprocess.run(['python3',R+'tools/reel.py',c,'/tmp/v.mp4'],check=True)
    subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/v.mp4','-i','/tmp/t.wav','-af','highpass=f=45,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-14:TP=-1.3','-ar','48000','-c:v','copy','-c:a','aac','-b:a','192k','-shortest',out+'.mp4'],check=True);print(out,round(T,1))
I='india_src/%s.jpg';G='story/Story_%02d.jpg'
if __name__=='__main__':
    make('Mila_India_Facts',[
    ("Three India facts that sound fake.",I%13,1.08,.12,[1.0,1.15],[.5,.1],[["3 INDIA FACTS",170,W],["THAT SOUND FAKE",165,P]],None,1),
    ("One. The Taj Mahal gets mud facials.",I%11,1.08,.1,[1.0,1.15],[.6,.05],[["THE TAJ MAHAL",165,W],["GETS MUD FACIALS",160,P]],None,1),
    ("Yes, like a spa day. It cleans the marble.",I%11,1.1,.15,[1.9,2.2],[.9,.0],[["A SPA DAY",190,W],["FOR MARBLE",180,P]],None,0),
    ("Two. Jaipur's old town is pink. By law.",I%12,1.08,.2,[1.0,1.15],[.6,.1],[["PINK CITY.",190,P],["BY LAW.",200,W]],None,1),
    ("Three. This snack has about a dozen names.",'india/India_01.jpg',1.08,.15,[1.0,1.15],[.6,.1],[["1 SNACK.",190,W],["ABOUT 12 NAMES.",175,P]],None,1),
    ("Pani puri, golgappa, puchka...",'india/India_01.jpg',1.1,.15,[1.5,1.7],[.45,.25],[["PANI PURI?",165,W],["GOLGAPPA? PUCHKA?",150,P]],None,0),
    ("What do you call it?",'india/India_08.jpg',1.05,1.0,[1.0,1.1],[.4,.1],[["WHAT DO YOU",140,W],["CALL IT?",205,P]],"TELL ME IN THE COMMENTS",1)])
    make('Mila_Gym_Tips',[
    ("You're probably doing these three wrong.",G%20,1.1,.12,[1.0,1.15],[.5,.1],[["YOU'RE DOING",150,W],["THESE 3 WRONG",175,P]],None,1),
    ("Deadlift. Keep the bar close to your legs.",G%1,1.08,.2,[1.0,1.2],[.4,.3],[["DEADLIFT:",150,P],["BAR CLOSE TO LEGS",155,W]],None,1),
    ("Squat. Push the floor away.",G%19,1.08,.2,[1.0,1.2],[.5,.4],[["SQUAT:",150,P],["PUSH THE FLOOR AWAY",140,W]],None,1),
    ("Row. Elbow to your hip, not to the ceiling.",G%16,1.08,.2,[1.0,1.2],[.5,.2],[["ROW:",150,P],["ELBOW TO YOUR HIP",155,W]],None,1),
    ("Save this. Your back will thank you.",G%4,1.05,.2,[1.0,1.12],[.5,.1],[["SAVE THIS",200,P]],"SEND IT TO YOUR GYM BUDDY",1),
    ("So, which one was you?",G%20,1.05,1.0,[1.3,1.1],[.45,.1],[["WHICH ONE",150,W],["WAS YOU?",205,P]],"COMMENT 1, 2 OR 3",1)])
