"""Deterministic comic layout from verified puzzle data and approved mascot illustrations."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from verify_pilot import verify_all

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "content/cards"
FONTS = ROOT / "content/fonts"
HEROES = ROOT / "content/visuals/comic-heroes"
W, H = 1080, 1350
INK = "#101A3A"; BG = "#FCE247"; PANEL = "#FFF6D6"; BLUE = "#2243AD"
BOX = {"Зелёный":"#248D63","Белый":"#FFFFFF","Янтарный":"#F3B43E","Синий":"#2762C8"}
SHAPES = {"circle":"#216DD4", "square":"#16896B", "triangle":"#D84C38"}

def font(n, bold=False):
    f = ImageFont.truetype(str(FONTS / "GolosText-wght.ttf"), n)
    f.set_variation_by_axes([700 if bold else 400])
    return f

def heading(n):
    return ImageFont.truetype(str(FONTS / "RussoOne-Regular.ttf"), n)

def wrap(d, text, f, maxw):
    lines=[]
    for paragraph in text.split("\n"):
        line=""
        for word in paragraph.split():
            test=(line+" "+word).strip()
            if line and d.textlength(test,font=f)>maxw:
                lines.append(line); line=word
            else:
                line=test
        if line: lines.append(line)
    if any(d.textlength(line,font=f)>maxw for line in lines):
        raise ValueError(f"Unbreakable text: {text}")
    return lines

def write(d,text,x,y,size=40,bold=False,width=970,leading=1.28,color=INK):
    f=font(size,bold)
    for line in wrap(d,text,f,width):
        d.text((x,y),line,font=f,fill=color,anchor="lt")
        y+=round(size*leading)
    return y

def outline_title(d,text,x,y,size=75):
    f=heading(size)
    if d.textlength(text,font=f)>510: raise ValueError("Header line too wide: "+text)
    d.text((x+8,y+7),text,font=f,fill=INK,stroke_width=5,stroke_fill=INK,anchor="lt")
    d.text((x,y),text,font=f,fill=PANEL,stroke_width=2,stroke_fill=INK,anchor="lt")

def new_canvas(p,answer=False):
    hero = Image.open(HEROES / (p["id"]+".png")).convert("RGB")
    if hero.width/hero.height < 2.3: raise ValueError("Hero ratio")
    im=Image.new("RGB",(W,H),BG); im.paste(ImageOps.fit(hero,(1080,432)),(0,0)); d=ImageDraw.Draw(im)
    d.rectangle((0,425,W,434),fill=INK)
    if answer:
        d.rounded_rectangle((62,38,235,84),radius=8,fill=PANEL,outline=INK,width=3)
        d.text((148,61),"РАЗБОР",font=heading(23),fill=INK,anchor="mm")
    size=80
    while True:
        lines=wrap(d,p["title"].upper(),heading(size),490)
        if len(lines)<=2:break
        size-=2
        if size<45:raise ValueError("Title cannot fit")
    y=112 if not answer else 117
    for line in lines:
        outline_title(d,line,62,y,size);y+=round(size*1.25)
    if y>390:raise ValueError("Header overflow")
    return im,d,460

def shape(d,k,x,y,r):
    col=SHAPES[k]
    if k=="circle":d.ellipse((x-r,y-r,x+r,y+r),fill=col,outline=INK,width=2)
    elif k=="square":d.rounded_rectangle((x-r,y-r,x+r,y+r),radius=4,fill=col,outline=INK,width=2)
    elif k=="triangle":d.polygon([(x,y-r-3),(x-r-3,y+r),(x+r+3,y+r)],fill=col,outline=INK)
    else:raise ValueError(k)

def tile(d,x,y,w,h,fill=PANEL,r=13):
    d.rounded_rectangle((x+6,y+6,x+w+6,y+h+6),radius=r,fill=INK)
    d.rounded_rectangle((x,y,x+w,y+h),radius=r,fill=fill,outline=INK,width=3)

def grid(d,p,y,highlight=None):
    spec=p["proof"]; rows=spec["grid"]; left=180; col=202; ch=93
    for c in range(len(rows[0])):
        d.text((left+c*col+col//2,y+8),str(c+1),font=font(30,True),fill=INK,anchor="mt")
    y+=39
    for ri,row in enumerate(rows):
        yy=y+ri*ch
        d.text((left-40,yy+43),spec["row_labels"][ri],font=font(32,True),fill=INK,anchor="mm")
        for ci,cell in enumerate(row):
            xx=left+ci*col
            coord=f"{spec['row_labels'][ri]}{ci+1}"
            fill="#84E1AF" if highlight==coord else PANEL
            d.rounded_rectangle((xx+6,yy+4,xx+col-6,yy+ch-5),radius=9,fill=fill,outline=INK,width=2)
            shape(d,cell["shape"],xx+col//2,yy+29,20)
            d.text((xx+col//2,yy+64),cell["label"],font=font(29,True),fill=INK,anchor="mm")
    return y+len(rows)*ch+18

def rows(d,p,y,highlight=()):
    for i,(name,seq) in enumerate(p["proof"]["rows"].items()):
        yy=y+i*66; fill="#84E1AF" if name in highlight else PANEL
        d.rounded_rectangle((54,yy+1,1024,yy+61),radius=9,fill=fill,outline=INK,width=2)
        d.text((117,yy+31),name,font=font(32,True),fill=INK,anchor="mm")
        for j,k in enumerate(seq):shape(d,k,268+j*181,yy+31,22)
    return y+len(p["proof"]["rows"])*66+16

def options(d,p,y):
    n=len(p["options"]); islogic=p["format"]=="logic"
    gap=14 if islogic else 10
    h=min(145 if islogic else 75,(1290-y-(n-1)*gap)//n)
    if h<58:raise ValueError(f"Option overflow {p['id']} at {y}")
    for i,op in enumerate(p["options"]):
        tile(d,47,y,986,h)
        d.ellipse((65,y+h//2-27,119,y+h//2+27),fill=BLUE)
        d.text((92,y+h//2),str(i+1),font=heading(30),fill="#fff",anchor="mm")
        if p["id"]=="BD-001" and h>=114:
            for j,name in enumerate(op.split(" · ")):
                x=151+j*211
                d.rounded_rectangle((x,y+12,x+182,y+71),radius=7,fill=BOX[name],outline=INK,width=2)
                d.text((x+91,y+98),name,font=font(29,True),fill=INK,anchor="mm")
        else:
            size=55 if p["id"]=="BD-002" else 36
            lines=wrap(d,op,font(size,True),850)
            lead=round(size*1.13)
            if len(lines)*lead>h-6:raise ValueError(f"Choice text overflow {p['id']}")
            write(d,op,147,y+(h-len(lines)*lead)//2+2,size,True,850,1.13)
        y+=h+gap
    return y

def question(p):
    im,d,y=new_canvas(p)
    y=write(d,p["prompt"],55,y,40,True,970,1.23)+22
    if p["format"]=="logic":
        for clue in p["clues"]:
            d.ellipse((60,y+9,78,y+27),fill=INK)
            y=write(d,clue,100,y,36,False,916,1.24)+7
        y+=12
    else:
        y=(grid(d,p,y) if p["proof"]["type"]=="grid_left" else rows(d,p,y))
    options(d,p,y)
    return im

def solution_card(p):
    im,d,y=new_canvas(p,True)
    result_index="ABCD".index(p["answer"])
    correct=f"{result_index+1}. {p['options'][result_index]}"
    tile(d,48,y,984,208,BLUE)
    d.text((77,y+22),"Правильный ответ",font=font(32,True),fill=PANEL,anchor="lt")
    end=write(d,correct,77,y+73,48,True,924,1.12,PANEL)
    if end>y+203:raise ValueError("Answer text overflow "+p["id"])
    y+=244
    y=write(d,"Почему?",55,y,43,True,970,1.15)+14
    y=write(d,p["explanation"],55,y,39,False,970,1.29)+18
    if y>1280:raise ValueError("Explanation overflow "+p["id"])
    # Show the exact solution visually, where it fits. Never include these in question assets.
    typ=p["proof"]["type"]
    if typ=="order" and y+134<1310:
        labels=[p["proof"]["labels"][v] for v in p["solution"]]
        if p["id"]=="BD-001":
            for i,label in enumerate(labels):
                x=62+i*244
                tile(d,x,y,220,122)
                d.rounded_rectangle((x+15,y+12,x+205,y+66),radius=8,fill=BOX[label],outline=INK,width=2)
                d.text((x+110,y+96),label,font=font(29,True),fill=INK,anchor="mm")
        else:
            for i,label in enumerate(labels):
                x=50+i*250;tile(d,x,y,232,112)
                d.text((x+116,y+56),label,font=font(28,True),fill=INK,anchor="mm")
    elif typ=="code" and y+130<1310:
        for i,v in enumerate(p["solution"]):
            x=226+i*220;tile(d,x,y,190,126,BLUE)
            d.text((x+95,y+63),str(v),font=heading(72),fill=PANEL,anchor="mm")
    elif typ=="grid_left" and y+160<1310:
        spec=p["proof"]; row=p["solution"][0]; c=int(p["solution"][1:])-1; r=spec["row_labels"].index(row)
        for j in (c-1,c):
            x=286+(j-(c-1))*275; tile(d,x,y,250,146,"#84E1AF" if j==c else PANEL)
            cell=spec["grid"][r][j]; shape(d,cell["shape"],x+125,y+44,27)
            d.text((x+125,y+97),f"{row}{j+1} · {cell['label']}",font=font(30,True),fill=INK,anchor="mm")
    elif typ in ("duplicate_rows","count_rows"):
        selected=p["solution"]; selected=[selected] if isinstance(selected,str) else selected
        height=78
        if y+len(selected)*height<1310:
            for i,label in enumerate(selected):
                yy=y+i*height;tile(d,54,yy,970,66,"#84E1AF")
                d.text((116,yy+33),label,font=font(32,True),fill=INK,anchor="mm")
                for j,k in enumerate(p["proof"]["rows"][label]):shape(d,k,268+j*181,yy+33,22)
    return im

def main():
    data=json.loads((ROOT/"content/pilot.json").read_text(encoding="utf-8"))
    verify_all(data); OUT.mkdir(parents=True,exist_ok=True)
    for kind,render in [("question",question),("answer",solution_card)]:
        sheet=Image.new("RGB",(1110,940),"#E6E6E6")
        for i,p in enumerate(data["puzzles"]):
            im=render(p); im.save(OUT/f"{p['id']}-{kind}.png",optimize=True)
            im.thumbnail((350,437),Image.Resampling.LANCZOS)
            sheet.paste(im,(10+(i%3)*365,10+(i//3)*465))
        sheet.save(OUT/f"preview-{kind}.png",optimize=True)
    print("Rendered 12 comic cards; generated art excluded from puzzle mechanics.")
if __name__=="__main__":
    main()
