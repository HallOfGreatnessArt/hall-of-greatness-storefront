from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import subprocess, os, math

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "dist"
OUT.mkdir(exist_ok=True)
W, H = 1080, 1920
GOLD = (214, 174, 92)
IVORY = (248, 244, 233)
DARK = (9, 12, 19)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)

def cover_fill(im, size=(W,H)):
    im = im.convert("RGB")
    scale = max(size[0]/im.width, size[1]/im.height)
    im = im.resize((int(im.width*scale), int(im.height*scale)), Image.Resampling.LANCZOS)
    x=(im.width-size[0])//2; y=(im.height-size[1])//2
    return im.crop((x,y,x+size[0],y+size[1]))

def text_center(draw, y, text, f, fill, stroke=0):
    box=draw.textbbox((0,0), text, font=f, stroke_width=stroke)
    draw.text(((W-(box[2]-box[0]))/2,y), text, font=f, fill=fill,
              stroke_width=stroke, stroke_fill=(0,0,0,150) if stroke else None)

def portrait_scene(path):
    im=Image.open(path).convert("RGB")
    bg=cover_fill(im).filter(ImageFilter.GaussianBlur(32))
    bg=ImageEnhance.Brightness(bg).enhance(.38)
    canvas=bg.convert("RGBA")
    # Portrait panel: keep the real face and appearance unchanged.
    subject=im.copy()
    subject.thumbnail((900,1320), Image.Resampling.LANCZOS)
    panel=Image.new("RGBA",(940,1360),(0,0,0,0))
    x=(940-subject.width)//2; y=(1360-subject.height)//2
    panel.alpha_composite(subject.convert("RGBA"),(x,y))
    mask=Image.new("L",panel.size,0); md=ImageDraw.Draw(mask)
    md.rounded_rectangle((0,0,939,1359),radius=38,fill=255)
    panel.putalpha(mask)
    canvas.alpha_composite(panel,((W-940)//2,180))
    d=ImageDraw.Draw(canvas)
    text_center(d,1580,"EMAD ALSHAYEB",font(74,True),IVORY,2)
    text_center(d,1685,"ARTIST  ·  AUTHOR  ·  RESEARCHER",font(31,True),GOLD)
    d.rounded_rectangle((330,1765,750,1773),radius=4,fill=GOLD)
    return canvas.convert("RGB")

def gallery_scene(files):
    canvas=Image.new("RGB",(W,H),DARK)
    # subtle warm radial glow
    glow=Image.new("RGB",(W,H),(30,22,14)).filter(ImageFilter.GaussianBlur(90))
    canvas=Image.blend(canvas,glow,.35)
    d=ImageDraw.Draw(canvas)
    text_center(d,220,"A WORLD OF IDEAS",font(66,True),IVORY)
    text_center(d,320,"ART  ·  BOOKS  ·  HUMAN STORIES",font(30,True),GOLD)
    if files:
        selected=files[:3]
        widths=[min(850, 760 if len(selected)==1 else 500) for _ in selected]
        y=520
        for i,p in enumerate(selected):
            im=Image.open(p).convert("RGB")
            im.thumbnail((widths[i],760),Image.Resampling.LANCZOS)
            frame=Image.new("RGB",(widths[i]+24,im.height+24),(190,150,75))
            frame.paste(im,(12,12))
            x=(W-frame.width)//2
            canvas.paste(frame,(x,y))
            y += frame.height + 34
            if y>1460: break
    else:
        text_center(d,850,"CREATIVITY WITH A HUMAN PURPOSE",font(42,True),IVORY)
        text_center(d,940,"A journey through art, thought and storytelling.",font(27),GOLD)
    text_center(d,1690,"ART. IDEAS. BOOKS. HUMAN LEGACY.",font(34,True),GOLD)
    return canvas

def end_scene():
    canvas=Image.new("RGB",(W,H),DARK)
    d=ImageDraw.Draw(canvas)
    d.rounded_rectangle((90,310,990,1610),radius=34,outline=GOLD,width=4)
    d.rounded_rectangle((112,332,968,1588),radius=28,outline=(95,74,43),width=2)
    text_center(d,690,"HALL OF",font(82,True),IVORY)
    text_center(d,800,"GREATNESS",font(94,True),GOLD)
    d.line((260,960,820,960),fill=GOLD,width=3)
    text_center(d,1030,"FOLLOW THE JOURNEY.",font(38,True),IVORY)
    text_center(d,1095,"DISCOVER THE VISION.",font(38,True),GOLD)
    text_center(d,1450,"EMAD ALSHAYEB",font(38,True),IVORY)
    return canvas

def main():
    portrait=ROOT/"portrait.jpg"
    if not portrait.exists():
        raise SystemExit("Missing video-assets/portrait.jpg")
    gallery=sorted([p for p in (ROOT/"gallery").glob("*") if p.suffix.lower() in {".jpg",".jpeg",".png",".webp"}]) if (ROOT/"gallery").exists() else []
    scenes=[portrait_scene(portrait),gallery_scene(gallery),end_scene()]
    paths=[]
    for i,im in enumerate(scenes):
        p=OUT/f"scene_{i+1}.png"; im.save(p,optimize=True); paths.append(p)
    # 5-second scenes with brief crossfades; final duration is exactly 15 seconds.
    cmd=["ffmpeg","-y"]
    for p in paths: cmd += ["-loop","1","-framerate","30","-t","5","-i",str(p)]
    cmd += ["-f","lavfi","-i","anullsrc=channel_layout=stereo:sample_rate=48000",
      "-filter_complex",
      "[0:v]zoompan=z='min(zoom+0.00035,1.06)':d=150:s=1080x1920:fps=30,format=yuv420p,fade=t=in:st=0:d=0.5[v0];"
      "[1:v]zoompan=z='min(zoom+0.00025,1.04)':d=150:s=1080x1920:fps=30,format=yuv420p,fade=t=in:st=0:d=0.5[v1];"
      "[2:v]zoompan=z='min(zoom+0.0002,1.03)':d=150:s=1080x1920:fps=30,format=yuv420p,fade=t=in:st=0:d=0.5,fade=t=out:st=4.5:d=0.5[v2];"
      "[v0][v1]xfade=transition=fade:duration=0.35:offset=4.65[x1];"
      "[x1][v2]xfade=transition=fade:duration=0.35:offset=9.65[v];"
      "[3:a]atrim=duration=15,asetpts=PTS-STARTPTS[a]",
      "-map","[v]","-map","[a]","-t","15","-r","30","-c:v","libx264","-preset","medium",
      "-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-movflags","+faststart",
      str(OUT/"EMAD_ALSHAYEB_15s_INTRO.mp4")]
    subprocess.run(cmd,check=True)
    print("Rendered:",OUT/"EMAD_ALSHAYEB_15s_INTRO.mp4")

if __name__=="__main__": main()
