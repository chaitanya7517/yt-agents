"""Build s035: own shot list (1-2 s cuts), Veo sounds low, voice, word captions. Run from this folder with python -X utf8."""
import subprocess, json, sys, shutil
from pathlib import Path
E=Path(__file__).parent; B=E/"build"; B.mkdir(exist_ok=True)
shutil.copy(E.parents[2]/"assets/fonts/NotoSansDevanagari-Bold.ttf",B)
T=json.load(open(E/"audio/times.json")); L=[x.strip() for x in open(E/"script.md",encoding="utf-8") if x.strip() and x[0]!="#"]
assert len(L)==len(T)==10
END=T[-1][1]+0.75
# line -> [(clip, clip start, share of the line, zoom)]
S=json.load(open(E/"shots.json"))
starts=[0]+[T[i][0]-0.06 for i in range(1,10)]+[END]
shots=[]
for i in range(10):
    d=starts[i+1]-starts[i]
    for c,s,q,z in S[i]: shots.append([c,s,d*q,z])
def ts(t): return f"0:{int(t//60):02d}:{t%60:05.2f}"
A="""[Script Info]
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Noto Sans Devanagari,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,7,3,2,60,60,600,1
Style: G,Noto Sans Devanagari,58,&H00FFFFFF,&H00FFFFFF,&H00202020,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,8,60,60,330,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
for t,(a,b) in zip(L,T):
    w=t.split(); g=[w[i:i+3] for i in range(0,len(w),3)]
    if len(g)>1 and len(g[-1])==1: g[-2].append(g[-1][0]); g.pop()
    n=sum(len(x) for x in w); p=a
    for q in g:
        e=p+(b-a)*sum(len(x) for x in q)/n
        A+=f"Dialogue: 0,{ts(p)},{ts(e)},C,,0,0,0,,{' '.join(q[:-1])} {{\\c&H00E6FF&}}{q[-1]}\n"; p=e
A+=f"Dialogue: 0,{ts(T[5][0])},{ts(T[5][1])},G,,0,0,0,,गरुड़ पुराण • अध्याय 13\n"
(B/"c.ass").write_text(A,encoding="utf-8")
cmd=["ffmpeg","-v","error","-y"]; f=""
for i,(c,s,d,z) in enumerate(shots):
    fr=round(d*30); d=fr/30; shots[i][2]=d
    cmd+=["-ss",str(s),"-t",f"{d+0.2:.3f}","-i",str(E/f"images/{c}.mp4")]
    f+=f"[{i}:v]fps=30,scale={int(1080*z)//2*2}:-2,crop=1080:1920,setsar=1,trim=end_frame={fr},setpts=PTS-STARTPTS[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=duration={d},afade=t=in:d=0.03,asetpts=PTS-STARTPTS[a{i}];"
n=len(shots); tot=sum(x[2] for x in shots)
mus=E.parent/"x2027-roshni/build/music.wav"
cmd+=["-i",str(E/"audio/voice.wav"),"-stream_loop","-1","-i",str(mus)]
warm=T[4][0]
f+="".join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[vv][sx];[vv]subtitles=c.ass:fontsdir=.[v];[{n}:a]loudnorm=I=-15:TP=-1.5,aresample=48000,aformat=channel_layouts=stereo,apad[vo];[sx]volume='if(lt(t,{warm}),0.38,0.20)':eval=frame[s2];[{n+1}:a]atrim=duration={tot-warm},aresample=48000,aformat=channel_layouts=stereo,volume=0.16,afade=t=in:d=1.5,adelay={int(warm*1000)}:all=1,apad[mu];[vo][s2][mu]amix=inputs=3:duration=shortest:normalize=0,alimiter=limit=0.89:level=0,afade=t=out:st={tot-0.35}:d=0.35[a]"
cmd+=["-filter_complex",f,"-map","[v]","-map","[a]","-t",f"{tot:.3f}","-c:v","libx264","-crf","19","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",str(E/"output/short.mp4")]
subprocess.run(cmd,check=True,cwd=B); print("OK",round(tot,2),n,"shots")
