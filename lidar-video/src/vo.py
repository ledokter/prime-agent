import subprocess, json, sys, numpy as np, wave
V="../voice/fr_FR-siwis-medium.onnx"
SR=22050
scenes=[
 ["Comment un LiDAR voit-il le monde en trois dimensions ?","Tout commence par la lumière."],
 ["Le capteur émet de brèves impulsions laser infrarouges, invisibles à l'œil nu, des centaines de milliers de fois par seconde."],
 ["Chaque impulsion frappe un obstacle, puis rebondit vers le capteur.","Le LiDAR mesure alors le temps de vol de cet aller-retour."],
 ["La lumière voyage à trois cent mille kilomètres par seconde.","La distance est donc égale à la vitesse de la lumière, multipliée par le temps, divisée par deux.","Dix nanosecondes ?","Un mètre cinquante."],
 ["Grâce à un miroir rotatif, ou à plusieurs faisceaux superposés, le LiDAR balaie toute la scène, sur trois cent soixante degrés."],
 ["Chaque mesure devient un point.","Ensemble, des millions de points forment un nuage : une carte en trois dimensions, précise au centimètre près."],
 ["Voitures autonomes, drones, cartographie, archéologie :","le LiDAR donne aux machines la perception de la profondeur."],
 ["Le LiDAR.","Voir le monde, à la vitesse de la lumière."],
]
# caption display text (digits for readability)
disp={"trois cent mille kilomètres":"300 000 kilomètres","trois cent soixante degrés":"360 degrés","Dix nanosecondes":"10 nanosecondes","Un mètre cinquante":"1,50 mètre"}
def tts(text):
    subprocess.run([sys.executable,"-m","piper","-m",V,"-f","tmp.wav"],input=text.encode(),check=True,capture_output=True)
    w=wave.open("tmp.wav"); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
    # trim silence
    idx=np.where(np.abs(a)>0.01)[0]; a=a[max(0,idx[0]-200):idx[-1]+800]
    return a
PRE=[1.2,0.45,0.45,0.45,0.45,0.45,0.45,0.6]; POST=0.45; GAP=0.32; LAST_POST=2.6
tl=[];T=0.0;full=[]
for i,ph in enumerate(scenes):
    t=PRE[i]; cues=[]; parts=[]
    for j,p in enumerate(ph):
        a=tts(p); d=len(a)/SR
        txt=p
        for k,v in disp.items(): txt=txt.replace(k,v)
        cues.append({"s":t,"e":t+d,"text":txt}); parts.append((t,a)); t+=d+GAP
    D=t-GAP+(LAST_POST if i==len(scenes)-1 else POST)
    for (o,a) in parts: full.append((T+o,a))
    tl.append({"start":T,"dur":D,"cues":cues}); T+=D
total=T
out=np.zeros(int(total*SR)+SR)
for o,a in full: s=int(o*SR); out[s:s+len(a)]+=a
wave_out=wave.open("vo_full.wav","wb"); wave_out.setnchannels(1); wave_out.setsampwidth(2); wave_out.setframerate(SR)
wave_out.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
json.dump({"total":total,"scenes":tl},open("timeline.json","w"),ensure_ascii=False,indent=1)
print("total",round(total,2)); [print(i,round(s["start"],2),round(s["dur"],2)) for i,s in enumerate(tl)]
