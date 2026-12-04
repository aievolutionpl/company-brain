"""Deterministic, editable SVG board; optional raster export via CairoSVG."""
from base64 import b64encode
from functools import lru_cache
from html import escape
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageOps, ImageFont

W,H=1600,2000

def rgb(hex_):return tuple(int(hex_[i:i+2],16)/255 for i in (1,3,5))
def lum(hex_):return sum(v*w for v,w in zip((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in rgb(hex_)),(.2126,.7152,.0722)))
def contrast(a,b):
    a,b=sorted((lum(a),lum(b)));return (b+.05)/(a+.05)
def readable(bg):return '#111827' if contrast(bg,'#111827')>=contrast(bg,'#FFFFFF') else '#FFFFFF'
def mix(a,b,t=.5):return '#'+''.join(f'{round((x*(1-t)+y*t)*255):02X}' for x,y in zip(rgb(a),rgb(b)))

@lru_cache(maxsize=256)
def font(size,bold=False):
    name='DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    try:return ImageFont.truetype(name,size)
    except OSError:return ImageFont.load_default(size=size)
def width(s,size,bold=False):return font(size,bold).getlength(s)

def wrap(s, maxw, size, bold=False):
    words=str(s).split(); lines=[]; line=''
    for word in words:
        if width(word,size,bold)>maxw:
            if line: lines.append(line);line=''
            part=''
            for char in word:
                if part and width(part+char,size,bold)>maxw:lines.append(part);part=''
                part+=char
            line=part
        elif line and width(line+' '+word,size,bold)>maxw:lines.append(line);line=word
        else:line=(line+' '+word).strip()
    if line:lines.append(line)
    return lines

class Board:
    def __init__(self):self.e=[]
    def rect(self,x,y,w,h,fill,rx=0,stroke=None):
        self.e.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="2"' if stroke else '')+'/>')
    def text(self,x,y,s,size=24,color='#111827',bold=False):
        self.e.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(str(s))}</text>')
    def block(self,x,y,s,w,h,size=29,minsize=18,color='#111827',bold=False):
        for z in range(size,minsize-1,-1):
            lines=wrap(s,w,z,bold);lead=round(z*1.35)
            if len(lines)*lead<=h:break
        cap=max(1,h//lead)
        if len(lines)>cap:
            lines=lines[:cap];last=lines[-1]
            while last and width(last+'…',z,bold)>w:last=last[:-1]
            lines[-1]=last+'…'
        for i,line in enumerate(lines):self.text(x,y+z+i*lead,line,z,color,bold)
    def raster(self,path,x,y,w,h,contain=False):
        with Image.open(path) as src:
            im=ImageOps.exif_transpose(src).convert('RGBA')
            if contain:
                im.thumbnail((w,h)); iw,ih=im.size;x+=(w-iw)//2;y+=(h-ih)//2;w,h=iw,ih
            else:im=ImageOps.fit(im,(w,h),method=Image.Resampling.LANCZOS)
            out=BytesIO();im.save(out,format='PNG');encoded=b64encode(out.getvalue()).decode('ascii')
        self.e.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="data:image/png;base64,{encoded}"/>')
    def export(self):return '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1600 2000" width="1600" height="2000">\n'+'\n'.join(self.e)+'\n</svg>\n'

def render_board(brand,meta,base,out,asset_path,svg_only=False):
    b=Board(); palette={c['role']:c['hex'] for c in brand['palette']}; bg=palette.get('background','#F4F4F1'); surface=palette.get('surface',mix(bg,'#FFFFFF',.6)); ink=palette.get('text',readable(bg)); primary=palette.get('primary','#5448C8'); accent=palette.get('accent',palette.get('secondary','#4D9BD8'))
    if contrast(ink,bg)<4.5:ink=readable(bg)
    si=ink if contrast(ink,surface)>=4.5 else readable(surface); muted=mix(si,surface,.25); border=mix(si,surface,.87); label=primary if contrast(primary,surface)>=4.5 else si
    pl=meta['locale']=='pl'; L=lambda en,p: p if pl else en
    status={'APPROVED':L('APPROVED','ZATWIERDZONE'),'OBSERVED':L('OBSERVED / REVIEW','OBSERWACJA / DO WERYFIKACJI'),'PROPOSED':L('PROPOSED / DRAFT','PROPOZYCJA / DRAFT')}[brand['status']]
    b.rect(0,0,W,H,bg);b.rect(0,0,W,16,primary);b.rect(1120,0,480,16,accent)
    b.text(66,78,'COMPANY BRAIN  /  BRAND DNA',24,ink,True);b.block(1020,52,status,510,50,20,15,ink,True)
    assets={a['id']:a for a in brand['assets'] if a['permission']=='APPROVED'}
    logo=next((a for a in assets.values() if a['kind']=='LOGO'),None)
    name_w=1120 if logo else 1450
    b.block(64,112,brand['name'],name_w,142,88,42,ink,True)
    b.block(69,259,brand['tagline'],1100,88,35,23,ink)
    if logo:
        b.rect(1240,110,294,210,surface,22, border);b.raster(asset_path(base,logo['path']),1262,132,250,166,True)
    b.rect(65,365,1470,2,border)
    left, lw, right, rw=65,830,925,610
    def card(x,y,w,h,title,num):
        b.rect(x,y,w,h,surface,22,border);b.text(x+28,y+44,num,20,label,True);b.text(x+78,y+44,title,25,si,True)
    card(left,395,lw,300,L('COLOUR SYSTEM','SYSTEM KOLORÓW'),'01')
    colors=brand['palette'][:12]; n=len(colors);cols=min(n or 1,6); rows=(n+cols-1)//cols; cell=(lw-56-(cols-1)*12)//cols; sh=80 if rows<=1 else 48
    for i,c in enumerate(colors):
        x=left+28+(i%cols)*(cell+12);y=462+(i//cols)*(107 if rows>1 else 0)
        b.rect(x,y,cell,sh,c['hex'],10,border);b.block(x,y+sh+6,c['name'],cell,24,17,12,si,True);b.text(x,y+sh+49 if rows<=1 else y+sh+42,c['hex'].upper(),16,muted)
    if n and rows==1:b.block(left+28,626,L('Exact HEX values from the supplied data.','Kody HEX zgodne z danymi wejściowymi.'),lw-56,48,20,16,muted)
    if not n:b.block(left+28,467,L('No verified palette. Neutral rendering only.','Brak zweryfikowanej palety. Render neutralny.'),lw-56,160,29,20,si)
    card(left,717,lw,345,L('TYPOGRAPHY','TYPOGRAFIA'),'02')
    t=brand['typography'];b.block(left+30,768,L('HEADLINE FONT','FONT NAGŁÓWKA')+'  /  '+t['headline'],lw-60,40,19,14,label,True)
    b.block(left+30,812,t['headline_sample'],lw-60,112,55,26,si,True)
    b.block(left+30,926,L('BODY FONT','FONT TEKSTU')+'  /  '+t['body'],lw-60,40,19,14,label,True)
    b.block(left+30,970,t['body_sample'],lw-60,64,25,18,si)
    b.text(left+30,1047,L('Preview font: DejaVu Sans','Font podglądu: DejaVu Sans'),14,muted)
    card(left,1084,lw,255,L('TONE OF VOICE','TON KOMUNIKACJI'),'03')
    for i,v in enumerate(brand['tone'][:8]):
        x=left+28+(i%4)*192;y=1155+(i//4)*76; b.rect(x,y,180,60,mix(surface,primary,.08),16,border);b.block(x+12,y+7,v,156,48,20,13,si,True)
    if len(brand['tone'])<=4 and brand['do']:
        b.block(left+28,1245,brand['do'][0],lw-56,72,23,17,muted)
    card(left,1361,lw,260,L('POSITIONING','POZYCJONOWANIE'),'04')
    b.block(left+28,1428,brand['positioning'],lw-56,170,34,21,si)
    card(left,1643,lw,235,L('BRAND LANGUAGE / CTA','JĘZYK MARKI / CTA'),'05')
    for i,v in enumerate(brand['ctas'][:6]):
        x=left+28+(i%2)*390;y=1713+(i//2)*47;b.rect(x,y+4,10,26,primary,5);b.block(x+23,y,v,355,43,23,16,si,True)
    b.text(right,428,L('VISUAL APPLICATIONS','PRZYKŁADY ZASTOSOWAŃ'),25,ink,True)
    applications=brand['applications'][:3]
    if not applications: applications=[{'title':L('Visual direction','Kierunek wizualny'),'description':brand['photo_direction']}]
    for i,a in enumerate(applications):
        y=451+i*474; ph=312; b.rect(right,y,rw,450,surface,22,border)
        asset=assets.get(a.get('asset_id')); x=right+12; yy=y+12; ww=rw-24
        if asset and asset['kind'] in {'PHOTO','ILLUSTRATIVE'}:
            b.raster(asset_path(base,asset['path']),x,yy,ww,ph)
            if asset['kind']=='ILLUSTRATIVE':
                b.rect(x+12,yy+12,230,34,'#111827',8);b.text(x+24,yy+36,L('ILLUSTRATIVE','ILUSTRACJA'),16,'#FFFFFF',True)
        else:
            c=primary if i%2==0 else accent; fg=readable(c)
            b.rect(x,yy,ww,ph,c,16);b.rect(x+25,yy+25,52,6,fg,3)
            b.text(x+25,yy+65,L('CONCEPT / TYPOGRAPHY','KONCEPT / TYPOGRAFIA'),17,fg,True)
            b.block(x+25,yy+89,a['title'],ww-50,160,55,29,fg,True)
            b.block(x+25,yy+254,brand['name'],ww-50,45,20,13,fg)
        b.block(right+24,y+337,a['title'],rw-48,43,28,20,si,True)
        b.block(right+24,y+383,a['description'],rw-48,58,22,15,si)
    if len(applications)<3:
        y=451+len(applications)*474
        b.rect(right,y,rw,1878-y,surface,22,border);b.text(right+27,y+49,L('CREATIVE DIRECTION','KIERUNEK KREATYWNY'),22,label,True);b.block(right+27,y+68,brand['photo_direction'],rw-54,max(70,1878-y-100),30,18,si)
    b.rect(0,1911,W,89,primary);footer=readable(primary)
    b.block(65,1928,brand['tagline'],1000,60,29,20,footer,True);b.text(1100,1964,'AI EVOLUTION POLSKA  /  2.0',20,footer,True)
    svg=out/'brand_guidelines.svg';svg.write_text(b.export(),encoding='utf-8')
    if not svg_only:
        import cairosvg
        cairosvg.svg2png(url=str(svg),write_to=str(out/'brand_guidelines.png'),output_width=W,output_height=H)
