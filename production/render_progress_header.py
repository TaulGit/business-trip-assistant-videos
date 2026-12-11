from pathlib import Path
import math
import subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

OUT = Path(__file__).resolve().parents[1] / '出差助手_三阶段进度顶栏.mp4'
W, H, FPS = 1080, 128, 60
LEFT, STEP, WIDTH = 36, 344, 320
STAGES = [('出差前', '发计划'), ('出差中', '随时记'), ('出差后', '生报告')]
S = 3
small = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 22*S)
large = ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc', 38*S)
paper = '#f6f8fe'
accent = '#5650d9'

@lru_cache(None)
def card(i, state):
    active = state == 'active'
    done = state == 'done'
    im = Image.new('RGB', (WIDTH*S, 97*S), paper)
    d = ImageDraw.Draw(im)
    def box(coords):
        return tuple(round(v*S) for v in coords)
    def line(points, col, width=2.2):
        d.line([box(p) for p in points], fill=col, width=round(width*S), joint='curve')
    color = 'white' if active else (accent if done else '#65738e')
    bg = accent if active else ('#e6e4ff' if done else '#e7ecf6')
    d.rounded_rectangle(box((0,23,54,77)), radius=16*S, fill=bg)
    if done:
        line([(14,50),(23,59),(40,40)],color,3)
    elif i == 0:
        line([(12,49),(41,37),(34,63),(25,54),(20,58),(20,52),(41,37)],color)
    elif i == 1:
        for x,height in zip((15,21,27,33,39),(8,18,28,15,9)):
            d.rounded_rectangle(box((x-1.4,50-height/2,x+1.4,50+height/2)),1*S,fill=color)
    else:
        line([(17,36),(32,36),(38,42),(38,64),(17,64),(17,36)],color)
        line([(31,36),(31,43),(38,43)],color)
        for y in (49,55):
            line([(22,y),(32,y)],color)
    d.text(box((72,48)), STAGES[i][0], font=small, anchor='lm', fill=accent if active else '#53617a')
    d.text(box((154,48)), STAGES[i][1], font=large, anchor='lm', fill='#30268c' if active else '#42516c')
    return im.resize((WIDTH,97),Image.Resampling.LANCZOS)

def frame(n):
    t = n / FPS
    im = Image.new('RGB',(W,H),paper)
    for i in range(3):
        elapsed = t-20*i
        state = 'future' if elapsed<0 else ('active' if elapsed<20 else 'done')
        phase = elapsed if state=='active' else elapsed-20
        if state!='future' and 0<=phase<0.36 and (i!=0 or state=='done'):
            u=phase/.36
            tile=Image.blend(card(i,'future' if state=='active' else 'active'),card(i,state),u*u*(3-2*u))
        else:
            tile=card(i,state)
        x=LEFT+i*STEP
        im.paste(tile,(x,0))
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((x,99,x+WIDTH-1,105),3,fill='#d6dcec')
        f=min(1,max(0,elapsed/(20-1/FPS)))
        if elapsed>=0:
            end=x+round((WIDTH-1)*f)
            d.rounded_rectangle((x,99,max(x+5,end),105),3,fill=accent)
            if state=='active':
                d.ellipse((end-6,96,end+6,108),fill=accent)
                d.ellipse((end-2,100,end+2,104),fill='white')
    return im

if __name__=='__main__':
    proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(OUT)],stdin=subprocess.PIPE)
    for n in range(60*FPS):
        proc.stdin.write(frame(n).tobytes())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError('Video encoding failed')
