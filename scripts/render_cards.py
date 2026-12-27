"""Render local, static draft PNG cards. No network or publication."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from verify_pilot import verify_all

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "content/cards"
W,H = 1080,1350
BG="#F5F2EA"; INK="#182B35"; SUB="#4A6066"; ACC="#B34C2E"; LINE="#D6DCD6"; PANEL="#FFFFFF"; TEAL="#2C6D68"
FONTS = Path("C:/Windows/Fonts")
def font(n,bold=False):
    return ImageFont.truetype(str(FONTS / ("segoeuib.ttf" if bold else "segoeui.ttf")), n)
def wrap(draw, text, f, maxw):
    lines=[]
    for paragraph in text.split("\n"):
        line=""
        for word in paragraph.split():
            cand=(line+" "+word).strip()
            if line and draw.textlength(cand,font=f)>maxw:
                lines.append(line); line=word
            else:
                line=cand
        if line: lines.append(line)
    return lines
def put_text(draw, text, x,y, size=34, color=INK,bold=False,maxw=930,leading=1.30):
    f=font(size,bold)
    for line in wrap(draw,text,f,maxw):
        if draw.textlength(line,font=f)>maxw:
            raise ValueError(f"Unbreakable line {line}")
        draw.text((x,y),line,font=f,fill=color,anchor="lt")
        y += round(size*leading)
    return y
def common(p,kind):
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,13),fill=TEAL)
    d.text((70,58),"РАЗМИНКА ДЛЯ МОЗГА",font=font(30,True),fill=SUB,anchor="lt")
    d.rounded_rectangle((810,48,1010,103),radius=27,fill=INK)
    d.text((910,76),p["id"],font=font(28,True),fill=BG,anchor="mm")
    d.text((70,139),kind,font=font(29,True),fill=ACC,anchor="lt")
    y=put_text(d,p["title"],70,190,size=64,bold=True,maxw=940,leading=1.17)+34
    d.line((70,1230,1010,1230),fill=LINE,width=2)
    d.text((70,1260),"ОДНА ЗАДАЧА  /  ОДНО РЕШЕНИЕ",font=font(25,True),fill=SUB,anchor="lt")
    d.text((1010,1260),"BRAIN DAILY",font=font(25,True),fill=TEAL,anchor="rt")
    return im,d,y
def shape(d,name,cx,cy,r):
    if name=="circle":
        d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=TEAL)
    elif name=="square":
        d.rounded_rectangle((cx-r,cy-r,cx+r,cy+r),radius=5,fill=INK)
    elif name=="triangle":
        d.polygon([(cx,cy-r-4),(cx-r-4,cy+r),(cx+r+4,cy+r)],fill=ACC)
    else:
        raise ValueError(name)
def grid_visual(d,p,y):
    spec=p["proof"]; rows=spec["grid"]; left=290; col=143; cell_h=110
    for c in range(len(rows[0])):
        d.text((left+c*col+col//2,y+7),str(c+1),font=font(30,True),fill=SUB,anchor="mt")
    y+=40
    for r,row in enumerate(rows):
        yy=y+r*cell_h
        d.text((left-35,yy+50),spec["row_labels"][r],font=font(31,True),fill=SUB,anchor="mm")
        for c,cell in enumerate(row):
            xx=left+c*col
            d.rounded_rectangle((xx+8,yy+4,xx+col-8,yy+cell_h-8),radius=15,fill=PANEL,outline=LINE,width=2)
            shape(d,cell["shape"],xx+col//2,yy+35,24)
            d.text((xx+col//2,yy+78),cell["label"],font=font(32,True),fill=INK,anchor="mm")
    return y+len(rows)*cell_h+20
def rows_visual(d,p,y):
    rows=p["proof"]["rows"]; h=75
    for idx,(key,row) in enumerate(rows.items()):
        yy=y+idx*h
        d.rounded_rectangle((130,yy+2,950,yy+h-5),radius=14,fill=PANEL,outline=LINE,width=2)
        d.text((174,yy+h//2),key,font=font(33,True),fill=SUB,anchor="mm")
        for i,s in enumerate(row):
            shape(d,s,330+i*169,yy+h//2,22)
    return y+len(rows)*h+18
def question(p):
    im,d,y=common(p,"ЛОГИКА" if p["format"]=="logic" else "ВНИМАТЕЛЬНОСТЬ")
    y=put_text(d,p["prompt"],70,y,size=37,maxw=940)+20
    if p["format"]=="logic":
        for clue in p["clues"]:
            d.ellipse((75,y+8,91,y+24),fill=ACC)
            y=put_text(d,clue,108,y,size=34,maxw=890)+11
        y=max(y+15,720)
    else:
        y=(grid_visual(d,p,y) if p["proof"]["type"]=="grid_left" else rows_visual(d,p,y))
    for i,op in enumerate(p["options"]):
        f=font(34,True); lines=wrap(d,op,f,805)
        height=max(66,len(lines)*42+20)
        if y+height>1210:
            raise ValueError(f"Question overflow {p['id']} at {y}")
        d.rounded_rectangle((70,y,1010,y+height),radius=17,fill=PANEL,outline=LINE,width=2)
        d.rounded_rectangle((82,y+10,134,y+height-10),radius=11,fill=INK)
        d.text((108,y+height//2),str(i+1),font=font(30,True),fill=BG,anchor="mm")
        put_text(d,op,153,y+10,size=34,bold=True,maxw=830,leading=1.23)
        y+=height+11
    return im
def answer(p):
    im,d,y=common(p,"РАЗБОР")
    d.rounded_rectangle((70,y,1010,y+210),radius=25,fill=TEAL)
    d.text((106,y+26),"ПРАВИЛЬНЫЙ ОТВЕТ",font=font(30,True),fill="#DEECE7",anchor="lt")
    option=str("ABCD".index(p["answer"])+1)+". "+p["options"]["ABCD".index(p["answer"])]
    end=put_text(d,option,106,y+80,size=47,color="#FFFFFF",bold=True,maxw=870,leading=1.14)
    if end>y+203: raise ValueError("Answer box overflow")
    y+=270
    d.text((70,y),"Почему именно так?",font=font(39,True),fill=INK,anchor="lt")
    y=put_text(d,p["explanation"],70,y+77,size=39,maxw=940,leading=1.40)
    if y>1170: raise ValueError("Explanation overflow")
    return im
def main():
    data=json.loads((ROOT/"content/pilot.json").read_text(encoding="utf-8")); verify_all(data); OUT.mkdir(exist_ok=True)
    full=[]
    for p in data["puzzles"]:
        for kind,im in [("question",question(p)),("answer",answer(p))]:
            target=OUT/f"{p['id']}-{kind}.png"
            im.save(target,optimize=True)
            full.append((kind,im))
    for kind in ("question","answer"):
        images=[im for k,im in full if k==kind]
        sheet=Image.new("RGB",(1110,940),"#DDE5E1")
        for i,im in enumerate(images):
            im.thumbnail((350,437),Image.Resampling.LANCZOS)
            sheet.paste(im,(10+(i%3)*365,10+(i//3)*465))
        sheet.save(OUT/f"preview-{kind}.png",optimize=True)
    print("Rendered 6 question cards, 6 answer cards, 2 contact sheets.")
if __name__=="__main__":
    main()
