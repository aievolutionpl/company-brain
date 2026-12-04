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
def readable(bg):return '#000000' if contrast(bg,'#000000')>=contrast(bg,'#FFFFFF') else '#FFFFFF'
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
    b=Board(); colors=brand['palette']; palette={c['role']:c['hex'] for c in colors}
    bg=palette.get('background','#F4F4F1'); surface=palette.get('surface',mix(bg,'#FFFFFF',.6)); ink=palette.get('text',readable(bg)); primary=palette.get('primary','#344C46'); accent=palette.get('accent',palette.get('secondary','#B17857'))
    if contrast(ink,bg)<4.5: ink=readable(bg)
    pl=meta['locale']=='pl'; L=lambda en,p: p if pl else en
    line=mix(ink,bg,.75)
    def rule(x,y,w): b.rect(x,y,w,1,line)
    def label(x,y,text): b.block(x,y,text,700,25,16,12,ink,True)
    def block(x,y,text,w,h,size=24,bold=False,color=None,minsize=14): b.block(x,y,str(text),w,h,size,minsize,color or ink,bold)
    def section(x,y,w,n,title):
        rule(x,y,w); label(x,y+13,n+'  /  '+title)
    b.rect(0,0,W,H,bg)
    b.block(76,54,'COMPANY BRAIN   /   BRAND GUIDELINES',850,30,18,14,ink,True)
    status=brand['status']; st=readable(primary)
    b.rect(1240,48,284,42,primary); block(1254,56,status,255,28,18,True,st)
    assets={a['id']:a for a in brand['assets'] if a['permission']=='APPROVED'}
    logo=next((a for a in brand['assets'] if a['kind']=='LOGO' and a['permission']=='APPROVED'),None)
    if not logo: logo=next((a for a in brand['assets'] if a['kind']=='LOGO' and a['permission']=='REFERENCE_ONLY'),None)
    block(76,112,brand['name'],1050 if logo else 1448,135,92,True,minsize=35)
    block(80,255,brand['tagline'],1000,54,30,minsize=18)
    if logo:
        b.rect(1200,112,324,150,surface)
        b.raster(asset_path(base,logo['path']),1214,120,296,128,True)
        if logo['permission']=='REFERENCE_ONLY':
            badge=L('OBSERVED · TO APPROVE','Z WITRYNY · DO ZATWIERDZENIA')
            b.rect(1200,269,324,30,ink);block(1210,273,badge,304,23,14,True,readable(ink),11)
    section(76,331,1448,'01',L('COLOUR SYSTEM','SYSTEM KOLORÓW'))
    shown=colors[:8]; n=len(shown)
    for i,c in enumerate(shown):
        x=76+i*1448//max(1,n); end=76+(i+1)*1448//max(1,n); w=end-x
        b.rect(x,383,w,146,c['hex']); fg=readable(c['hex'])
        block(x+10,392,c['name'],w-20,43,21,True,fg,12)
        block(x+10,469,c['hex'].upper(),w-20,23,16,True,fg,10)
        block(x+10,494,c['role'].upper()+'  /  '+f'{contrast(c["hex"],ink):.1f}:1',w-20,24,13,False,fg,9)
    if not shown: block(76,400,L('No palette supplied','Brak palety'),1000,60)
    block(950,544,L('RATIO VS BRAND TEXT','KONTRAST Z TEKSTEM MARKI'),574,18,12,False,minsize=10)
    section(76,560,890,'02',L('TYPOGRAPHY / DEJAVU SANS PREVIEW','TYPOGRAFIA / PODGLĄD DEJAVU SANS'))
    t=brand['typography']; block(76,607,'Aa',210,160,133,True,minsize=80)
    block(307,610,t['headline_sample'],650,78,43,True,minsize=22)
    block(309,701,t['body_sample'],650,68,22,minsize=14)
    block(76,777,L('HEADLINE','NAGŁÓWEK')+'  /  '+t['headline'],426,32,15,True,minsize=11)
    block(510,777,L('BODY','TEKST')+'  /  '+t['body'],452,32,15,True,minsize=11)
    section(1006,560,518,'03',L('POSITIONING','POZYCJONOWANIE'))
    block(1006,610,brand['positioning'],518,190,28,minsize=16)
    section(76,833,890,'04',L('TONE & LANGUAGE','TON I JĘZYK'))
    tone=brand['tone'][:8]
    for i,v in enumerate(tone):
        x=76+(i%4)*222;y=881+(i//4)*47
        col=mix(bg,primary,.13);fg=ink if contrast(ink,col)>=4.5 else readable(col)
        b.rect(x,y,208,36,col);block(x+10,y+7,v,188,25,16,True,fg,11)
    label(76,1001,L('DO','RÓB'));label(515,1001,L('AVOID','UNIKAJ'))
    for i,item in enumerate(brand['do'][:3]): block(76,1031+i*37,'+  '+item,418,32,19,minsize=13)
    for i,item in enumerate(brand['dont'][:3]): block(515,1031+i*37,'–  '+item,443,32,19,minsize=13)
    section(1006,833,518,'05','CTA')
    for i,v in enumerate(brand['ctas'][:6]):
        yy=881+i*43;block(1006,yy,'↗',28,30,21,True);block(1041,yy,v,483,32,20,True,minsize=13)
    section(76,1189,1448,'06',L('APPLICATIONS','ZASTOSOWANIA'))
    apps=brand['applications'][:3]
    if not apps: apps=[{'title':L('Visual direction','Kierunek wizualny'),'description':brand['photo_direction']}]
    for i,a in enumerate(apps):
        x=76+i*493; y=1238; w=462; h=410; asset=assets.get(a.get('asset_id'))
        if asset and asset['kind'] in {'PHOTO','ILLUSTRATIVE'}:
            b.raster(asset_path(base,asset['path']),x,y,w,h)
            if asset['kind']=='ILLUSTRATIVE':
                b.rect(x+12,y+12,180,32,'#111827');block(x+20,y+18,L('ILLUSTRATIVE','ILUSTRACJA'),164,22,14,True,'#FFFFFF',10)
        else:
            c=[primary,accent,surface][i]; fg=readable(c)
            b.rect(x,y,w,h,c)
            if i==0:
                b.rect(x+27,y+67,w-54,1,fg)
                block(x+27,y+25,'01  /  '+L('BRAND CONCEPT','KONCEPT MARKI'),w-54,30,14,True,fg,10)
                block(x+27,y+133,a['title'],w-54,160,54,True,fg,25)
                block(x+27,y+355,brand['name'],w-54,28,17,False,fg,11)
            elif i==1:
                block(x+27,y+35,brand['name'],w-54,70,24,True,fg,14)
                block(x+27,y+156,brand['tagline'],w-54,155,44,True,fg,22)
                block(x+27,y+360,'02  /  '+L('BRAND CONCEPT','KONCEPT MARKI'),w-54,25,14,True,fg,10)
            else:
                block(x+27,y+25,'03  /  '+L('BRAND CONCEPT','KONCEPT MARKI'),w-54,25,14,True,fg,10)
                block(x+27,y+100,'Aa',w-54,140,110,True,fg,50)
                block(x+27,y+276,a['title'],w-54,100,35,True,fg,18)
        block(x,1662,a['title'],w,44,24,True,minsize=15)
        block(x,1708,a['description'],w,90,19,minsize=13)
    rule(76,1844,1448)
    block(76,1867,brand['tagline'],850,46,22,False,minsize=14)
    block(1040,1867,'Company Brain · AI Evolution Polska',484,46,17,True,minsize=12)
    svg=out/'brand_guidelines.svg';svg.write_text(b.export(),encoding='utf-8')
    if not svg_only:
        import cairosvg
        cairosvg.svg2png(url=str(svg),write_to=str(out/'brand_guidelines.png'),output_width=W,output_height=H)
