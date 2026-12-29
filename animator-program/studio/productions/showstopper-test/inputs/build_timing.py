import os, json
import numpy as np, librosa, soundfile as sf
from scipy.signal import find_peaks

base=os.path.dirname(os.path.abspath(__file__))
d=np.load(os.path.join(base,"features.npz"))
fps=float(d["fps"]); sr=22050; hop=256
duration=float(sf.info(os.path.join(base,"medley.wav")).duration)
_,fast=librosa.beat.beat_track(onset_envelope=d["onset"],sr=sr,hop_length=hop,bpm=137,tightness=300)
ft=fast/fps

# The first beat is irregular and is opposite the main parity; omit it from the slow pulse.
slow=fast[1::2]
st=slow/fps

meta=[
 dict(id="S0",name="Overture",start=0.0,vocal_start=3.9,vocal_start_range=[3.8,4.1],vocal_confidence="medium",boundary_confidence="high",
      notes="Opening word 'Jumbotron' was missed by the full-track transcription; two shorter passes locate it near 3.8-4.0 s. 'I don't want to be your man' begins around 6.2-7.5 s. The first several seconds have a weaker rhythmic pulse. Instrumental transition follows the end of the vocals near 14.4 s; bass returns at about 14.9 s."),
 dict(id="S1",name="A Love Note",start=float(ft[41]),vocal_start=18.2,vocal_start_range=[18.1,18.4],vocal_confidence="medium",boundary_confidence="medium",
      notes="Started at the vocal phrase. The preceding instrumental passage from about 14.9 s could instead be treated as this section's intro."),
 dict(id="S2",name="Haole Tourist",start=float(ft[73]),vocal_start=32.1,vocal_start_range=[32.0,32.3],vocal_confidence="medium",boundary_confidence="medium",
      notes="Two shorter transcription passes agree on about 32.1 s. The full-track timestamp of 30.8 s stretches the first word across the preceding pause."),
 dict(id="S3",name="What Is Time",start=float(ft[121]),vocal_start=53.2,vocal_start_range=[52.9,53.6],vocal_confidence="medium",boundary_confidence="low",
      notes="No distinct instrumental change detected near the vocal entry. Boundary follows the vocal phrase and the regular phrase grid."),
 dict(id="S4",name="Shipwreck'd",start=float(ft[169]),vocal_start=74.0,vocal_start_range=[73.3,74.1],vocal_confidence="medium",boundary_confidence="medium",
      notes="The vocal appears to enter as a pickup slightly before the main phrase beat. The full-track transcription put a low-confidence first word at 73.3 s; two shorter passes put the first word near 74.0 s. A smaller spectral change occurs near 72.1 s."),
 dict(id="S5",name="Finale",start=float(ft[201]),vocal_start=88.4,vocal_start_range=[88.0,88.8],vocal_confidence="low",boundary_confidence="low",
      notes="Transcription passes disagree on the start of 'Author' (88.0 and 88.8 s). The arrangement also changes around 86.7 s, which could be used as an earlier cut. Rhythm is less distinct around 100-106 s. Closing audio ends with the file near 117.7 s."),
]

def r1(x): return round(float(x),1)
def r2(xs): return [round(float(x),2) for x in xs]

def acorr(x,lag):
 x=x-x.mean()
 return float(np.dot(x[:-lag],x[lag:])/(np.dot(x,x)+1e-12))

def peak_ac(x,bpm):
 lag=int(round(60/bpm*fps))
 return max(acorr(x,l) for l in range(max(1,lag-1),lag+2))

sections=[]
for i,m in enumerate(meta):
 a=float(m["start"])
 b=float(meta[i+1]["start"]) if i+1<len(meta) else duration
 sel=(ft>=a)&(ft<b)
 slowsel=(st>=a)&(st<b)
 idx=np.flatnonzero(sel)
 slope=np.polyfit(idx,ft[idx],1)[0]
 bpm_fast=60/slope
 env=d["onset"][int(a*fps):int(b*fps)].astype(float)
 intervals=np.diff(ft[idx])
 good=float(np.mean(np.abs(intervals-slope)/slope<.12))
 print(m["id"],f"{a:.2f}-{b:.2f}","fast fit",round(bpm_fast,2),"slow",round(bpm_fast/2,2),
       "median",round(60/np.median(intervals),2),
       "ac fast",round(peak_ac(env,bpm_fast),2),"ac slow",round(peak_ac(env,bpm_fast/2),2),
       "regular",round(good,2),"n",int(sel.sum()),int(slowsel.sum()))
 m.update(end=b,_fast=ft[sel],_slow=st[slowsel],_bpm=bpm_fast)
 sections.append(m)

slope=np.polyfit(np.arange(len(ft)),ft,1)[0]
print("overall",60/slope,30/slope,"median",60/np.median(np.diff(ft)))
fit=np.polyval(np.polyfit(np.arange(len(ft)),ft,1),np.arange(len(ft)))
print("residual max",np.max(np.abs(fit-ft)),"rms",np.sqrt(np.mean((fit-ft)**2)))

if __name__=="__main__":
 out=[]
 for m in sections:
  a,b=m["start"],m["end"]
  # Both counting levels are supported; primary animation grid uses the slower pulse.
  conf={
   "S0":"medium","S1":"medium","S2":"medium","S3":"medium","S4":"medium","S5":"medium"
  }[m["id"]]
  s={
   "id":m["id"],"name":m["name"],
   "start":r1(a),"end":r1(b),"vocal_start":m["vocal_start"],
   "vocal_start_range":m["vocal_start_range"],
   "vocal_start_confidence":m["vocal_confidence"],
   "boundary_confidence":m["boundary_confidence"],
   "bpm":int(round(m["_bpm"]/2)),
   "alternate_bpm":int(round(m["_bpm"])),
   "confidence":conf,
   "confidence_note":"The recurring pulse is clear for most of the section, but slow and double-time counts are both plausible. Local variation of a few BPM is possible.",
   "beat_times":r2(m["_slow"]),
   "alternate_beat_times":r2(m["_fast"]),
   "notes":m["notes"],
  }
  out.append(s)
 out[-1]["end"]=round(duration,2)
 data={
  "source":"showstopper-medley.m4a",
  "duration":round(duration,2),
  "time_unit":"seconds",
  "status":"Automatic estimate; not verified by listening.",
  "method":"faster-whisper small and base word timestamps, plus librosa onset tracking, spectral changes, and phrase spacing.",
  "overall":{
   "bpm":int(round(30/slope)),
   "alternate_bpm":int(round(60/slope)),
   "confidence":"medium",
   "notes":"The whole medley stays on approximately one pulse. The style changes are not clear tempo changes. Primary BPM is the slower count, suited to the ballad and reggae feel; alternate BPM is twice as fast and matches librosa's default beat tracker. Individual short windows vary by roughly 1-3 BPM, so do not treat the differences between sections as deliberate tempo changes.",
   "beat_times":r2(st),
   "alternate_beat_times":r2(ft),
  },
  "boundary_convention":"Sections are contiguous. Each section after S0 starts on the estimated phrase beat nearest its vocal entry, so any preceding instrumental transition is included at the end of the previous section. Boundaries are estimates, roughly within 0.5-1 s; earlier arrangement changes are noted where relevant. Some vocal estimates, especially S4, fall a fraction of a second before the phrase boundary; these differences are within the timing uncertainty.",
  "confidence_scale":"Qualitative assessment, not a probability. Neither tempo level should be treated as confirmed.",
  "sections":out,
 }
 with open(os.path.join(base,"showstopper-timing.json"),"w") as f:
  json.dump(data,f,indent=2,ensure_ascii=False)
  f.write("\n")
