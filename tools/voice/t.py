from kokoro_onnx import Kokoro
import soundfile as sf
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
print([v for v in k.get_voices() if v[:2] in('af','bf')])
L=["They said I can't lift one hundred kilos of rice.","Fifty on this side.","Fifty on that side.","Cute.","So... could you do it?"]
for v in ('af_heart','af_bella','af_nicole'):
    for i,t in enumerate(L):
        a,sr=k.create(t,voice=v,speed=1.0,lang='en-us');sf.write(f'{v}_{i}.wav',a,sr);print(v,i,round(len(a)/sr,2))
