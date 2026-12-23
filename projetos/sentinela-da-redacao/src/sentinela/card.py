"""Card 2160x2700: foto nítida, desfoque de 60% só na região do texto."""
from PIL import Image, ImageFilter, ImageDraw, ImageFont
import textwrap
def make_card(photo, headline, out, blur_pct=0.60, size=(2160,2700)):
    img=Image.open(photo).convert("RGB")
    # cover crop
    scale=max(size[0]/img.width,size[1]/img.height)
    img=img.resize((round(img.width*scale),round(img.height*scale)))
    x=(img.width-size[0])//2; y=(img.height-size[1])//2
    img=img.crop((x,y,x+size[0],y+size[1]))
    radius=max(1,int(58*blur_pct))
    blurred=img.filter(ImageFilter.GaussianBlur(radius))
    dark=Image.new("RGB",size,(0,0,0)); blurred=Image.blend(blurred,dark,0.28)
    mask=Image.new("L",size,0); d=ImageDraw.Draw(mask)
    top=int(size[1]*0.52)
    for yy in range(top,size[1]):
        d.line([(0,yy),(size[0],yy)],fill=int(255*min(1,(yy-top)/(size[1]*0.16))))
    img=Image.composite(blurred,img,mask)
    d=ImageDraw.Draw(img)
    try: font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",118)
    except OSError: font=ImageFont.load_default()
    lines=textwrap.wrap(headline,width=22)[:5]
    yy=int(size[1]*0.66)
    for line in lines:
        d.text((90,yy),line,font=font,fill="white",stroke_width=3,stroke_fill=(0,0,0)); yy+=142
    img.save(out,quality=92); return out
