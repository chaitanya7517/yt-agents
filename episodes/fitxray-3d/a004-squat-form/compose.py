"""a004 final pass: zoomed-out layout (video in a soft-edged card) + top HUD/pill labels + AYAS end card with app voice.
Run from the episode folder after build_short.py render (output/base.mp4)."""
import subprocess
from PIL import Image, ImageDraw, ImageFilter

w, h = 930, 1654
m = Image.new('L', (w, h), 0)
ImageDraw.Draw(m).rounded_rectangle((30, 30, w - 30, h - 10), 40, fill=255)
m.filter(ImageFilter.GaussianBlur(24)).save('build/fgmask.png')
L = [[0.25, 4.6, 'build/L0.png'], [4.74, 8.1, 'build/H1.png'], [8.14, 11.3, 'build/H2.png'], [11.38, 12.6, 'build/H2x.png'],
     [12.68, 18.95, 'build/H3.png'], [19.02, 22.0, 'build/H4.png'], [22.08, 26.95, 'build/H4s.png'], [27.04, 29.2, 'build/H5.png'],
     [29.28, 31.7, 'build/L6.png'], [31.8, 35.0, 'build/L7.png']]
END = 8.3
inp = ['-i', 'output/base.mp4', '-loop', '1', '-i', 'build/fgmask.png']
for a, b, p in L:
    inp += ['-loop', '1', '-framerate', '30', '-t', '35', '-i', p]
inp += ['-i', 'build/endcard.mp4', '-i', 'audio/app.wav']
ne = 2 + len(L)
na = ne + 1
f = ("[0:v]split[a][b];[a]scale=1080:1920,boxblur=40:2,eq=brightness=-0.4[bg];[b]scale=930:1654[fg0];"
     "[1:v]format=gray,scale=930:1654[m];[fg0][m]alphamerge[fg];[bg][fg]overlay=75:262:shortest=1[v0];")
prev = 'v0'
for i, (a, b, p) in enumerate(L, 1):
    f += f"[{i+1}:v]format=rgba,fade=t=in:st={a}:d=0.18:alpha=1[l{i}];[{prev}][l{i}]overlay=0:0:enable='between(t,{a},{b})':shortest=1[v{i}];"
    prev = f'v{i}'
f += f"[{prev}]fps=30,format=yuv420p,setsar=1[main];[{ne}:v]fps=30,scale=1080:1920,format=yuv420p,setsar=1[end];"
f += (f"[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[{na}:a]aresample=48000,aformat=channel_layouts=stereo,"
      f"adelay=350|350,apad=whole_dur={END}[a1];[main][a0][end][a1]concat=n=2:v=1:a=1[vo][ao]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', f, '-map', '[vo]', '-map', '[ao]', '-c:v', 'libx264',
                '-crf', '17', '-preset', 'slow', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', 'output/short.mp4'], check=True)
