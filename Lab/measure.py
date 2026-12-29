"""Measure pitch where two Praat methods agree. For mono 16 kHz files."""
import numpy as np
from pathlib import Path
import soundfile as sf
import parselmouth as pm
import csv,json
# Reference excerpts chosen by listening. Intervals in seconds. Counts include filled pauses.
TURN={
'A1':[(.02,4.68,20),(5.87,10.83,16),(11.30,12.64,4),(14.23,16.03,6)],
'A2':[(16.40,18.04,8),(51.94,53.24,5),(53.70,55.74,9),(92.03,97.12,17)],
'A3':[(22.22,27.32,21),(27.60,33.17,20),(34.07,35.52,5),(35.93,39.07,16)],
'A4a':[(41.64,43.68,10),(44.89,46.69,6),(47.21,48.48,5),(76.04,77.57,7),(78.35,82.34,18),(84.54,86.82,10),(89.13,90.13,5)],
'A4b':[(103.16,104.93,7),(105.53,109.41,12),(111.05,112.57,5),(113.73,117.17,14),(117.83,119.23,5),(119.99,121.71,7),(122.15,124.56,10),(125.39,126.82,6),(127.20,128.21,3),(129.13,130.77,7),(132.72,134.49,7),(135.03,137.15,9),(137.77,139.12,5),(142.02,144.30,11),(145.12,147.68,9),(152.95,154.83,8)],
'A5':[(154.94,160.34,22)],'A6':[(160.41,163.62,15)],
'B1':[(.01,2.11,14),(2.32,5.10,17)],'B2':[(5.15,8.88,33),(9,12.82,27)],'B3':[(12.97,16.36,24)],
'C1':[(.0,4.44,25)],'C2':[(4.52,9.99,32)],'C2+':[(10.02,11.15,7)],'C1b':[(14.01,16.32,14)],
'D1':[(.06,1.66,8),(1.80,5.10,15),(5.13,7.64,13),(7.68,10.26,13),(10.32,12.52,6),(12.59,15.56,15),(15.60,19.05,18),(19.12,21.12,5),(21.16,22.67,8)]}
def measure(x,sr=16000,ceiling=345):
    s=pm.Sound(np.asarray(x,dtype='float64'),sr)
    pitch=dict(time_step=.01,pitch_floor=72,pitch_ceiling=ceiling,silence_threshold=.10)
    a,b=s.to_pitch_ac(**pitch),s.to_pitch_cc(**pitch)
    ta, tb=a.xs(), b.xs()
    f=a.selected_array['frequency']
    g=b.selected_array['frequency'][np.abs(tb[0]-ta).__truediv__(.01).round().astype(int).clip(0,len(tb)-1)]
    i=(ta*sr).round().astype(int)
    I=np.r_[0,np.cumsum(x.astype('float64')**2)]
    step=int(.012*sr)
    power=(I[i+step]-I[i-step])/(2*step)
    db=10*np.log10(1e-15+power)
    ok=(f>0)&(g>0)&(np.abs(12*np.log2((g+.00001)/(f+.00001)))<1)&(db>np.percentile(db,90)-16)&(a.selected_array['strength']>.46)
    return f[ok],len(f)
def stats(z,n):
    if not len(z): return dict(p10=None,f0=None,p90=None,st=None,coverage=0)
    a,b,c=np.percentile(z,[10,50,90])
    return dict(p10=round(float(a),2),f0=round(float(b),2),p90=round(float(c),2),st=round(float(12*np.log2(c/a)),2),coverage=round(len(z)/n,3))
def process(base,out):
    rows=[];summary={}
    for key,cuts in TURN.items():
        z=[];frames=0;dur=0;syllables=0
        with sf.SoundFile(str(base/(key[0]+'.wav'))) as f:
            assert f.channels==1 and f.samplerate==16000
            for start,end,count in cuts:
                f.seek(round(start*16000)); x=f.read(round((end-start)*16000))
                a,n=measure(x,ceiling=425 if key in ['A6','C2+'] else 345)
                z.extend(a);frames+=n;dur+=end-start;syllables+=count
                rows.append(dict(turn=key,start=start,end=end,syllables=count,rate=round(count/(end-start),2),**stats(a,n)))
        summary[key]=dict(seconds=round(dur,2),rate=round(syllables/dur,2),**stats(z,frames))
        print(key,summary[key])
    with (out/'turns.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    (out/'summary.json').write_text(json.dumps(summary,indent=2))
if __name__=='__main__':
    import sys
    process(Path(sys.argv[1]),Path(sys.argv[2]))
