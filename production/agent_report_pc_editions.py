from agent_report_scene import FF, OUT, font, reveal, sat
from PIL import Image, ImageDraw
import subprocess, math
from pathlib import Path

W,H=572,1280
ink='#21243A'; dim='#526078'; purple='#5744CB'; green='#0B755B'; bg='#F5F6FB'
line1='读取本周出差记录，生成报告'
line2='并创建 OA 流程。'
CHAT_TITLE=28
CHAT_BODY=22
AVATAR_SIZE=56
def scene(t,monitor):
    im=Image.new('RGB',(W,H),bg)
    d=ImageDraw.Draw(im)
    def text(x,y,s,n=23,col=ink,b=False):
        d.text((x,y),s,font=font(n,b),fill=col,anchor='lt')
    def box(x,y,r,z,c,rad=16,stroke=None):
        d.rounded_rectangle((x,y,r,z),rad,fill=c,outline=stroke,width=2)
    def spark(x,y,n,col):
        d.polygon([(x,y-n),(x+n*.32,y-n*.32),(x+n,y),(x+n*.32,y+n*.32),(x,y+n),(x-n*.32,y+n*.32),(x-n,y),(x-n*.32,y-n*.32)],fill=col)
    d.rectangle((0,0,W,112),fill='#25283D')
    box(24,32,78,86,purple,15);spark(51,59,16,'white')
    text(94,29,'我的 Agent',31,'white',True);text(96,75,'个人工作区',16,'#C9CDDB')
    text(432,52,'本地运行',19,'#DDDDED');d.ellipse((413,57,421,65),fill='#7BDFB5')
    text(24,147,'出差报告',41,ink,True)
    box(218,149,501,190,'#E7E4F8',16);text(236,157,'PC端Agent本地运行',25,'#51418A')
    text(26,208,'今天  10:24',17,dim)
    sent=t>=2.45
    if monitor:
        box(24,255,548,509,'#272A40',18)
        box(36,267,536,483,'#F4F3FD',10)
        d.rectangle((36,286,536,309),fill='#E5E3F3')
        text(53,277,'桌面 Agent',18,dim,True)
        for i in range(3):d.ellipse((474+i*17,284,481+i*17,291),fill='#ABA5C7')
        box(55,320,518,465,'#E7E3FC' if sent else 'white',13)
        text(74,335,reveal('/trip-report',t,.52),30,purple,True)
        text(74,384,reveal(line1,t-.52,.85),26)
        text(74,424,reveal(line2,t-1.37,.55),26)
        text(431,431,'已发送' if sent else '发送',18,green if sent else purple,True)
        # Hinged keyboard deck viewed from slightly above.
        d.polygon([(26,505),(546,505),(568,552),(4,552)],fill='#A8ADBE')
        d.rounded_rectangle((81,508,491,512),2,fill='#575C74')
        for row in range(3):
            for key in range(16):
                x=61+key*28-row*2
                y=516+row*7
                d.rounded_rectangle((x,y,x+23,y+4),1,fill='#585D74')
        d.rounded_rectangle((242,537,330,547),3,outline='#737990',width=2)
        d.polygon([(4,552),(568,552),(560,558),(12,558)],fill='#777D93')
    elif sent:
        y=268+int(15*(1-sat((t-2.45)/.22))**2)
        box(62,y,463,y+159,'#E7E3FC',19)
        d.polygon([(461,y+22),(474,y+29),(461,y+36)],fill='#E7E3FC')
        text(82,y+16,'/trip-report',26,purple,True)
        text(82,y+66,line1,CHAT_BODY);text(82,y+106,line2,CHAT_BODY)
        # Standalone, open notebook in the same 56 px bounds as the Agent avatar.
        x,top=480,y+3
        box(x+4,top,x+51,top+38,'#565875',5)
        box(x+7,top+3,x+48,top+34,'#C7C2F3',3)
        d.polygon([(x+8,top+28),(x+29,top+8),(x+41,top+8),(x+16,top+31)],fill='#DBD7FA')
        d.polygon([(x+4,top+38),(x+51,top+38),(x+55,top+51),(x,top+51)],fill='#9698AE')
        for row in range(2):
            for key in range(8):
                kx=x+8+5*key
                d.rectangle((kx,top+40+row*3,kx+3,top+41+row*3),fill='#60627C')
        box(x+21,top+47,x+34,top+50,'#DADAE5',1)
        d.polygon([(x,top+51),(x+55,top+51),(x+52,top+AVATAR_SIZE-1),(x+3,top+AVATAR_SIZE-1)],fill='#646780')
    off=80 if monitor else 0
    if t>=2.85:
        y=490+off
        size=42 if monitor else AVATAR_SIZE
        top=y-(size-42)//2
        box(24,top,24+size-1,top+size-1,purple,round(size/4))
        spark(24+size//2,top+size//2,round(size*.31),'white')
        text(24+size+11,y+3,'Agent',CHAT_TITLE,ink,True)
        text(77,y+55,reveal('我来整理本周记录，创建出差报告流程。',t-2.85,.75),CHAT_BODY)
    for i,(a,b,label) in enumerate([(3.6,5.15,'调用本地 Skill · trip-report'),(5.15,7.15,'读取出差助手的本周记录'),(7.15,10.2,'生成出差报告')]):
        if t<a:continue
        y=604+off+i*51
        if i:d.line((44,y-23,44,y),fill='#CFD5DE',width=2)
        if t>=b:
            d.ellipse((30,y,58,y+28),fill='#D6EEE5')
            d.line([(36,y+14),(42,y+20),(52,y+9)],fill=green,width=3)
        else:d.arc((31,y+1,57,y+27),int(t*260)%360,int(t*260)%360+250,fill=purple,width=3)
        text(78,y,label,23 if monitor else CHAT_BODY)
    if t>=7.55:
        y=760+off
        box(73,y,548,y+152,'white',14,'#D9DDE9')
        text(92,y+18,'本周出差报告',26,ink,True)
        text(92,y+71,reveal('现场进展　已确认方案，完成首批联调。',t-7.8,1),21 if monitor else CHAT_BODY)
        text(92,y+109,reveal('后续待办　协调增援，排定复测时间。',t-8.9,1),21 if monitor else CHAT_BODY)
    if t>=10.35:
        y=945+off;done=t>=12.35
        text(75,y,'已创建 OA 流程' if done else '正在创建 OA 流程…',27,green if done else purple,True)
        if done:
            box(73,y+47,548,y+144,'#E0F2EB',15)
            text(94,y+62,'出差报告流程',24,ink,True);text(94,y+103,'报告已填入，草稿待确认',21,green)
        else:
            box(75,y+57,543,y+64,'#E1DFF0',3)
            box(75,y+57,82+int(461*sat((t-10.35)/2)),y+64,purple,3)
    editing=not monitor and not sent
    y=1095 if editing else 1182
    box(22,y,550,1250,'white',20,'#D4D7E4')
    if editing:
        text(42,y+15,reveal('/trip-report',t,.52),26,purple,True)
        text(42,y+65,reveal(line1,t-.52,.85),CHAT_BODY)
        text(42,y+104,reveal(line2,t-1.37,.55),CHAT_BODY)
    else:text(42,y+22,'给 Agent 发送消息…',21,dim)
    box(488,1196,532,1236,purple if editing else '#E7E8F1',12)
    c='white' if editing else dim
    d.line([(499,1217),(510,1206),(521,1217)],fill=c,width=3)
    d.line((510,1206,510,1226),fill=c,width=3)
    return im

if __name__=='__main__':
    for monitor,name in [(False,'笔记本头像版'),(True,'笔记本屏幕版')]:
        out=OUT.with_name(OUT.stem+'_'+name+'.mp4')
        proc=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-s','572x1280','-pix_fmt','rgb24','-r','30','-i','-','-i',str(OUT),'-map','0:v','-map','1:a:0','-vf','fps=60','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
        for n in range(480):proc.stdin.write(scene(n/30,monitor).tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Encoding failed')

