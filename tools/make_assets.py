#!/usr/bin/env python3
"""Generate assets/print.png and assets/demo.gif with PIL, mirroring the dark
standings table columns UI (accent #22d3ee). Deterministic, offline."""
import math, os
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.join(os.path.dirname(__file__),".."); ASSETS=os.path.join(ROOT,"assets")
ACCENT=(34, 211, 238); BG=(6, 18, 26); CARD=(14, 36, 48); LINE=(30, 74, 94)
TEXT=(240,244,248); MUTED=(168,178,190); SECOND=(250, 204, 21)
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"; BOLD="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(s,b=False): return ImageFont.truetype(BOLD if b else FONT,s)
def hero(d,box,t):
    x0,y0,x1,y1=box; w,h=x1-x0,y1-y0; cx,cy=(x0+x1)/2,(y0+y1)/2
    variant="table"
    if variant=="wheel":
        R=min(w,h)*0.42
        cols=[ACCENT,SECOND,(56,189,248),(74,222,128),(250,204,21),(167,139,250)]
        for i in range(52):
            a0=-90+i*360/52; a1=a0+360/52-1.5
            grow=min(1.0,t*1.4)
            if i/52>grow: continue
            d.pieslice([cx-R,cy-R,cx+R,cy+R],a0,a1,fill=cols[(i//6)%len(cols)])
        r=R*0.62; d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=CARD,outline=LINE,width=2)
        d.text((cx,cy-16),"52",font=font(44,True),fill=TEXT,anchor="mm")
        d.text((cx,cy+22),"weeks",font=font(16),fill=MUTED,anchor="mm")
        for i,lab in enumerate(["JAN","APR","JUL","OCT"]):
            a=math.radians(-90+i*90); d.text((cx+math.cos(a)*(R+18),cy+math.sin(a)*(R+18)),lab,font=font(14,True),fill=MUTED,anchor="mm")
    elif variant=="bracket":
        cols=[ACCENT,SECOND,(56,189,248),(74,222,128)]
        rounds=4; colw=w/rounds
        for r in range(rounds):
            n=2**(rounds-1-r); reveal=min(1.0,t*1.5)
            for i in range(n):
                if (r*8+i)/15>reveal: continue
                y=y0+h*(i+0.5)/n; x=x0+r*colw+10
                d.rounded_rectangle([x,y-20,x+colw-34,y+20],radius=10,fill=(30,22,28),outline=cols[r],width=2)
                d.ellipse([x+10,y-7,x+24,y+7],fill=cols[r])
                d.rectangle([x+32,y-4,x+colw-52,y+4],fill=(90,80,90))
                if r<rounds-1:
                    ny=y0+h*(i//2+0.5)/(n//2); nx=x0+(r+1)*colw+10
                    d.line([x+colw-34,y,x+colw-12,y],fill=cols[r],width=3)
                    d.line([x+colw-12,y,x+colw-12,ny],fill=cols[r],width=3)
                    d.line([x+colw-12,ny,nx,ny],fill=cols[r],width=3)
        d.text((x1-70,cy-58),"★",font=font(40,True),fill=(250,204,21),anchor="mm")
    elif variant=="table":
        rows=8; rh=h/rows; reveal=min(1.0,t*1.5)
        for i in range(rows):
            if i/rows>reveal: continue
            y=y0+i*rh+4
            zone=ACCENT if i<2 else ((74,222,128) if i<4 else ((248,113,113) if i>=rows-2 else LINE))
            d.rounded_rectangle([x0+8,y,x1-8,y+rh-8],radius=10,fill=(16,30,40),outline=LINE)
            d.rectangle([x0+8,y+6,x0+14,y+rh-14],fill=zone)
            d.text((x0+34,y+rh/2-4),str(i+1),font=font(18,True),fill=TEXT,anchor="mm")
            d.rectangle([x0+60,y+rh/2-9,x0+60+w*0.34,y+rh/2+1],fill=(120,150,170))
            for j in range(5):
                fx=x0+w*(0.52+j*0.09)
                d.ellipse([fx-9,y+rh/2-13,fx+9,y+rh/2+5],fill=[(74,222,128),(148,163,184),(248,113,113)][(i+j)%3])
            d.text((x1-36,y+rh/2-4),str(38-i*3),font=font(20,True),fill=ACCENT,anchor="mm")
    else: # ring
        R=min(w,h)*0.44; cols=[ACCENT,(74,222,128),(56,189,248),(251,146,60),(167,139,250)]
        for ring,rr in enumerate((R,R*0.78,R*0.56)):
            d.ellipse([cx-rr,cy-rr,cx+rr,cy+rr],outline=LINE,width=2)
        reveal=min(1.0,t*1.5)
        for i in range(99):
            if i/99>reveal: continue
            a=math.radians(-90+i*360/99); rr=R if i%3==0 else (R*0.78 if i%3==1 else R*0.56)
            x,y=cx+math.cos(a)*rr,cy+math.sin(a)*rr
            d.ellipse([x-5,y-5,x+5,y+5],fill=cols[i%len(cols)])
        d.text((cx,cy-14),"99",font=font(46,True),fill=ACCENT,anchor="mm")
        d.text((cx,cy+24),"agents",font=font(16),fill=MUTED,anchor="mm")
def bar(d,x,y,w,label,value,color,suffix=""):
    d.text((x,y),label,font=font(16),fill=TEXT)
    d.text((x+w,y),f"{value:.0f}{suffix}",font=font(16,True),fill=TEXT,anchor="ra")
    d.rounded_rectangle([x,y+24,x+w,y+38],radius=7,fill=(38,42,52))
    d.rounded_rectangle([x,y+24,x+max(16,w*min(100,max(0,value))/100),y+38],radius=7,fill=color)
def frame(w,h,t):
    img=Image.new("RGB",(w,h),BG); d=ImageDraw.Draw(img)
    d.ellipse([-240,-280,560,280],fill=CARD)
    d.rounded_rectangle([36,30,104,98],radius=18,fill=CARD,outline=ACCENT,width=2)
    d.text((70,64),"1798",font=font(21,True),fill=ACCENT,anchor="mm")
    d.text((122,34),"League Table Calculator",font=font(33,True),fill=TEXT)
    d.text((122,76),"Tiebreakers, zones and form in one table",font=font(16),fill=MUTED)
    for i,lang in enumerate(("EN","PT","ES")):
        x=w-250+i*74; fill=ACCENT if i==0 else CARD
        d.rounded_rectangle([x,38,x+62,76],radius=19,fill=fill,outline=LINE)
        d.text((x+31,57),lang,font=font(16,True),fill=(10,12,16) if i==0 else MUTED,anchor="mm")
    d.rounded_rectangle([36,118,w//2-12,166],radius=24,fill=CARD,outline=LINE)
    d.text((58,142),"Liga Fictícia · 14 matches",font=font(18,True),fill=TEXT,anchor="lm")
    d.rounded_rectangle([w//2+12,118,w-36,166],radius=24,fill=CARD,outline=LINE)
    d.text((w//2+34,142),"Leader: Verde FC",font=font(18,True),fill=TEXT,anchor="lm")
    pw=int(w*0.60)
    d.rounded_rectangle([36,186,36+pw,h-36],radius=24,fill=CARD,outline=LINE)
    d.text((58,204),"STANDINGS TABLE COLUMNS",font=font(15,True),fill=ACCENT)
    hero(d,(58,232,14+pw,h-96),t)
    d.text((58,h-72),"Add a result → table recalculates",font=font(15),fill=MUTED)
    cx=56+pw; cw=w-cx-36
    d.rounded_rectangle([cx,186,w-36,h-36],radius=24,fill=CARD,outline=LINE)
    d.text((cx+22,204),"POINTS (LEADER)",font=font(15,True),fill=ACCENT)
    grow=min(1.0,t*1.6)
    d.text((cx+22,232),"8 pts",font=font(50,True),fill=TEXT)
    y=310
    for label,value,color in [('Verde FC', 80, (250, 204, 21)), ('Azul EC', 70, (34, 211, 238)), ('Coral SC', 70, (34, 211, 238))]:
        bar(d,cx+22,y,cw-44,label,value*grow,color); y+=58
    return img
def main():
    os.makedirs(ASSETS,exist_ok=True)
    frame(1280,800,0.85).save(os.path.join(ASSETS,"print.png"))
    frames=[frame(960,600,i/23) for i in range(24)]
    frames[0].save(os.path.join(ASSETS,"demo.gif"),save_all=True,append_images=frames[1:],duration=110,loop=0)
    print("wrote assets/print.png assets/demo.gif")
if __name__=="__main__": main()
