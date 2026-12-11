from pathlib import Path
import math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import render_video2 as ui

out=Path(__file__).resolve().parents[1] / '出差助手_出差中随时记.mp4'
draft='今天到海桐市，拜访一家制造企业。试点进展顺利。生产预测模型是这个月的重点，需要技术支持。他们还想建个设备检测平台。'
notes=['今日走访海桐市一家制造企业。','1. 试点项目进展顺利。','2. 本月重点是生产预测模型，需技术支持。','3. 客户计划搭建设备监测平台。']
fields=[('走访地点','海桐市 · 某制造企业'),('项目进展','试点项目正常推进。'),('本月重点','生产预测模型，需要技术支持。'),('后续待办','协调技术支持，跟进设备监测平台需求。')]
body=ImageFont.truetype(ui.FONT_REG,29)
bold=ImageFont.truetype(ui.FONT_BD,30)
head=ImageFont.truetype(ui.FONT_BD,48)
def title(label,color):
    w=int(head.getlength(label))+108
    layer=Image.new('RGBA',(w+80,138));d=ImageDraw.Draw(layer)
    d.rounded_rectangle((40,32,w+40,116),42,fill=(15,23,42,30))
    layer=layer.filter(ImageFilter.GaussianBlur(12));d=ImageDraw.Draw(layer)
    d.rounded_rectangle((40,21,w+40,105),42,fill='white')
    d.ellipse((75,56,89,70),fill=color);d.text((105,63),label,font=head,anchor='lm',fill='#0f172a')
    return layer
beats=[(0,'途中随时记 · 说出走访进展','#7c3aed'),(9.4,'识别优化 · 自动整理要点','#7c3aed'),(12.4,'AI 理解中 · 提取关键信息','#0ea5e9'),(13.6,'出差记录 · 自动归纳待办','#10b981')]
titles=[title(s,c) for _,s,c in beats]
bg=ui.STUDIO_BG.copy()
ui.paste_centered(bg,ui.GLOW_BLUE,300,600,alpha=.7)
ui.paste_centered(bg,ui.GLOW_PURP,780,1280,alpha=.55)
ui.paste_centered(bg,ui.PHONE_SHADOW,540,1071,scale=.99,alpha=.85)
def lines(s,w):
    rows=['']
    for c in s:
        if body.getlength(rows[-1]+c)>w:rows.append('')
        rows[-1]+=c
    return rows
from functools import lru_cache
lines=lru_cache(None)(lines)
def render(t):
    frame=bg.copy();scr=ui.chat_shell.copy();d=ImageDraw.Draw(scr)
    def text(x,y,s,f=body,c='#172033'):
        d.text((x,y),s,font=f,fill=c,anchor='lt')
    if t<12.4:
        d.rectangle((0,1000,740,1540),fill='#f7f8fa')
        d.rounded_rectangle((24,1020,590,1277),16,fill='white',outline='#e2e8f0',width=2)
        rows=lines(draft[:int(len(draft)*min(1,max(0,(t-.16)/9.0)))],530) if t<9.4 else sum([lines(l,530) for l in notes[:min(4,1+int((t-9.4)*4))]],[])
        for i,l in enumerate(rows):text(40,1041+i*39,l)
        d.rounded_rectangle((603,1204,716,1270),14,fill='#ef4444')
        text(628,1220,'发送',ui.font_send,'white')
        if t<9.4:
            for j in range(23):
                h=6+25*abs(math.sin(t*11+j*.75))*(1-.6*abs(j-11)/11)
                x=172+j*18;d.rounded_rectangle((x,1389-h,x+6,1389+h),3,fill=(59+3*j,130-j,246))
        else:
            if t<10.65:
                text(270,1372,'识别优化并整理中',body,'#626980')
                for j in range(3):
                    phase=(t-9.4)*7-j*.95
                    y=1384-5*math.sin(phase)
                    x=212+j*17
                    radius=4.5+1.2*math.sin(phase)
                    d.ellipse((x-radius,y-radius,x+radius,y+radius),fill=('#5985ee','#6770ed','#865ce3')[j])
            else:
                text(266,1372,'已整理为三个要点',body,'#64748b')
                d.line([(224,1387),(233,1395),(250,1376)],fill='#7063d7',width=4)
    else:
        rows=sum([lines(l,535) for l in notes],[])
        d.rounded_rectangle((118,265,715,306+len(rows)*44),15,fill='#d6e5ff')
        for i,l in enumerate(rows):text(139,286+i*44,l)
        if t<13.6:ui.draw_thinking_bubble(scr,4.5+(t-12.4)*.47,600)
        else:
            items=[('已保存本次出差记录。',bold,'#172033',54)]
            for k,v in fields:
                items.append((k,bold,'#334155',48))
                items.extend((l,body,'#172033',46) for l in lines(v,534))
            items.append(('有新进展，随时告诉我。',body,'#64748b',50))
            budget=int((t-13.6)*22);shown=[]
            for s,f,c,h in items:
                if budget<=0:break
                shown.append((s[:budget],f,c,h));budget-=len(s)
            y=616;scr.alpha_composite(ui.avatar_img.resize((57,57)),(25,591))
            d.rounded_rectangle((98,591,687,y+sum(row[3] for row in shown)+8),15,fill='white')
            for s,f,c,h in shown:text(120,y,s,f,c);y+=h
    scr.putalpha(ui.SCREEN_MASK);frame.alpha_composite(scr,(170,275));frame.alpha_composite(ui.phone_shell,(148,253))
    n=max(i for i,(s,_,_) in enumerate(beats) if t>=s)
    u=ui.ease_out_expo(ui.norm(t,beats[n][0],beats[n][0]+.34))
    ui.paste_centered(frame,titles[n],540,184+15*(1-u),alpha=u)
    if 11.85<t<12.48:
        u=ui.ease_out_expo(ui.norm(t,11.85,12.25));ui.paste_centered(frame,ui.cursor_img,830+90*(1-u),1512+70*(1-u),scale=.82,alpha=min(u,1-ui.norm(t,12.31,12.48)))
    ui.draw_ripples(frame,830,1512,t,12.27,max_r=105)
    d=ImageDraw.Draw(frame);d.rounded_rectangle((380,1892,700,1899),4,fill='#cbd5e1');d.rounded_rectangle((380,1892,388+int(312*t/20),1899),4,fill=beats[n][2])
    return frame.convert('RGB')
if __name__=='__main__':
    tmp=out.with_suffix('.render.mp4')
    cmd=[ui.imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','60','-i','-','-i',str(Path(__file__).with_name('trip_dictation.wav')),'-af','atempo=1.25,adelay=160,apad','-t','20','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',str(tmp)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(1200):p.stdin.write(render(i/60).tobytes())
    p.stdin.close();assert p.wait()==0;tmp.replace(out)
