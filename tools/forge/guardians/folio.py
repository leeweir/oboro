"""Small, bookmarked comparison book for phones and desktop PDF readers.
Originals and Cycles prints remain separate. JPEGs are temporary PDF assets.
Use a TrueType font with Chinese text via OBORO_TEXT when building off macOS.
"""
import json, os, subprocess, tempfile
from pathlib import Path
from reportlab import rl_config
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from pypdf import PdfReader
from plates import dimension, ffmpeg
from spec import BASE, ART, SHOW, ROLES, dst
from series import order

rl_config.useA85 = False
rl_config.invariant = False
W,H = 1200,674
M = 38
WIDTH = W-2*M
INK, SNOW, SAND, MILK = '#09141e','#fff9ee','#e6dac6','#f5f0e6'
FOG, OCHRE, GOLD, RED = '#b5c2c8','#74491c','#ecc47d','#993729'
TITLE='胧月 · 人物志'
PATH=BASE/'output/pdf/Oboro-Comparison.pdf'
ROOT=BASE/'Art/Concepts'
PAGES=len(order)*3+2
LABELS=['雨夜定妆','三视图与兵装','材质特写']
SEALS='壹贰叁肆'
CJK='TextSC'
HAND='Ink'
ROMAN='Helvetica'
BODY_FONT=os.getenv('OBORO_TEXT','/Library/Fonts/Arial Unicode.ttf')
NOTES={
    'Sakuya':(
        '竹笠比原稿略窄，白狐面的轮廓更清楚。左手按鞘，披风翻起，绣在背后的月和白鹤一起露出来。',
        '左肩披甲，右臂留给拔刀的动作。站姿下，白鹤的羽尖顺着披风的褶皱垂落。',
        [('Kasa','竹笠','四十道笠骨托住细竹篾。|红色绑线从笠顶穿到外沿。'),
         ('Grip','执刀','戴着皮手套的右手扣紧刀柄，|虎口贴着刀镡。'),
         ('Embroidery','月鹤','鹤翼顺着披风的折痕起伏，|金线勾出一弯残月。')]),
    'Akaki':(
        '修罗轮的金属边缘比原画更亮。四柄祭器撑开外轮廓，武者双手压在身前，大太刀斜向水面。',
        '取下背轮和祭器后，能看清白发落在肩甲后方，披风从两肩一直垂到小腿。',
        [('Crest','八瓣纹','胸前铜镜压在赤漆甲片上。|背轮和斧面也有同一枚家纹。'),
         ('Grip','大太刀','双手一前一后握住刀柄，|腕甲在刀镡上方交叠。'),
         ('Votive','修罗轮','镂空的背轮连接四条铜臂，|左上方的铜臂握着一柄短斧。')]),
    'Tengu':(
        '模型的蓝黑飞羽更密。长翼从肩背向上扬起，与腰后的短翼拉开距离，薙刀沿短翼斜伸向水面。',
        '取下四翼后，可以看到马尾沿背心垂到腰间。单齿木屐的支点落在脚掌下方。',
        [('Plume','四翼','覆羽压住长飞羽的根部，|翼梢的羽轴和羽缘泛出冷光。'),
         ('Grip','薙刀','指尖扣住朱漆长柄，|斜向缠绕的绳股在掌心收紧。'),
         ('Fan','鸦羽扇','金色扇骨从红绳结处分开，|蓝黑扇面与身后的羽翼同色。')]),
    'Raijin':(
        '雷公的站姿比原稿更宽，腰间粗绳的结移到正中。七面鼓在肩背上方排成弧形，双槌一高一低。',
        '鼓架下半圈留空，背肌之间露出一道纵沟。左肩的金色雷痕绕到前臂，右肩保留青灰肤色。',
        [('Thunder','七雷鼓','铜钉沿鼓面围成一圈，|金箍衔接鼓皮和朱漆鼓身。'),
         ('Grip','金刚槌','铜肋围住青玉，|玉芯里透出细亮的裂纹。'),
         ('Knot','注连绳','粗绳由多股细绳拧成，|两道白色纸垂沿绳结垂下。')])
}

def key(n,i=0):
    return n+str(i)
def master(n,label='Key-Art'):
    folder=ROOT/('Sakuya-02' if n=='Sakuya' else 'Guardians-02')
    if n!='Sakuya':folder/=n
    return folder/(n+'-'+label+'.png')
def chapter(n):return ROLES[n].split(' · ')[1]
def measure(font,s,pt):
    return pdfmetrics.stringWidth(s,font,pt)

class Folio:
    def __init__(self,scratch,dest):
        pdfmetrics.registerFont(TTFont(CJK,BODY_FONT))
        pdfmetrics.registerFont(TTFont(HAND,str(SHOW/'ink/Titles.ttf')))
        self.pdf=c=canvas.Canvas(str(dest),pagesize=(W,H),pageCompression=1,
                                invariant=0,initialFontName=ROMAN,lang='zh-CN')
        c.setTitle(TITLE+'　原画与 Blender 造型对照')
        c.setAuthor('Oboro')
        c.setSubject('朔夜、赤鬼武者、鸦天狗、雷公的定妆、三视图、兵装和材质')
        c.setCreator('Oboro · Blender / Cycles')
        c.setViewerPreference('DisplayDocTitle','true')
        self.scratch=scratch
        self.pics={}
        self.links=0

    def box(self,x,y,w,h,color):
        self.pdf.setFillColor(HexColor(color))
        self.pdf.rect(x,H-y-h,w,h,stroke=0,fill=1)

    def words(self,x,y,s,pt=17,color=SNOW,font=CJK,align='left',limit=None):
        # Positions use a top-left origin and optical centres.
        width=measure(font,s,pt)
        if align=='right':x-=width
        if align=='middle':x-=width*.5
        assert x>=0 and x+width<=W+.5,(s,x,width)
        assert not limit or width<=limit,(s,width,limit)
        if font in (CJK,HAND):
            coverage=pdfmetrics.getFont(font).face.charWidths
            assert all(ord(ch) in coverage for ch in s),(font,s,[ch for ch in s if ord(ch) not in coverage])
        self.pdf.setFont(font,pt)
        self.pdf.setFillColor(HexColor(color))
        self.pdf.drawString(x,H-y-pt*(.322 if font==CJK else .312 if font==HAND else .352),s)

    def caption(self,x,y,width,body):
        lines=body.split('|')
        assert len(lines)==2,(body,lines)
        for i,row in enumerate(lines):
            self.words(x,y+i*27,row,18,FOG,limit=width+6)

    def photo(self,path,x,y,w,h,maximum=1350,fill=False,quality=4):
        iw,ih=dimension(path)
        px=min(iw,maximum)
        cache=(path,px,quality)
        if cache not in self.pics:
            dest=self.scratch/f'{len(self.pics):02}.jpg'
            subprocess.run([ffmpeg,'-nostdin','-v','error','-threads','2','-i',path,
                            '-filter_threads','2','-vf',f'scale={px}:-2:flags=lanczos,format=yuvj444p',
                            '-threads','2','-frames:v','1','-q:v',str(quality),'-update','1',dest],check=True)
            self.pics[cache]=str(dest)
        ratio=(max if fill else min)(w/iw,h/ih)
        a,b=iw*ratio,ih*ratio
        px=x+.5*(w-a)
        py=y+.5*(h-b)
        c=self.pdf
        c.saveState()
        if fill:
            region=c.beginPath()
            region.rect(x,H-y-h,w,h)
            c.clipPath(region,stroke=0,fill=0)
        else:
            assert px>=x-.01 and py>=y-.01
        c.drawImage(self.pics[cache],px,H-py-b,a,b)
        c.restoreState()

    def mark(self,x,y,side,ch):
        self.box(x,y-side*.5,side,side,RED)
        self.box(x+2,y-side*.5+2,side-4,side-4,'#cf8959')
        self.box(x+3,y-side*.5+3,side-6,side-6,RED)
        self.words(x+side*.5,y,ch,side*.765,SNOW,HAND,'middle')

    def link(self,target,x,y,w,h):
        assert 0<=x<x+w<=W and 0<=y<y+h<=H
        self.pdf.linkRect('',target,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
        self.links+=1

    def page(self,tag,title,level=0,light=False):
        self.light=light
        self.gold=OCHRE if light else GOLD
        self.text=INK if light else SNOW
        self.mute='#5e554a' if light else FOG
        self.line='#c4b8a5' if light else '#495059'
        self.pdf.bookmarkPage(tag)
        self.pdf.addOutlineEntry(title,tag,level=level,closed=False)
        self.box(0,0,W,H,MILK if light else INK)

    def rule(self,y):
        self.box(M,y,WIDTH,.75,self.line)

    def finish(self,n=None):
        num=self.pdf.getPageNumber()
        muted=self.mute
        accent=self.gold
        self.rule(H-51)
        if num!=1:
            self.words(M,H-25,'胧月',25,accent,HAND)
            self.words(M+62,H-25,'人物志',17,self.text,HAND)
            self.link('home',M-7,H-44,137,40)
            nav=[(key(r),chapter(r)) for r in order]+[('scale','同尺')]
            for x,(dest,name) in zip((397,496,610,707,797),nav):
                chosen=(n is not None and key(n)==dest) or (num==PAGES and dest=='scale')
                self.words(x,H-25,name,15,accent if chosen else muted,CJK,'middle')
                if chosen:self.box(x-11,H-50.5,22,2,accent)
                self.link(dest,x-42,H-47,84,44)
        else:
            self.words(M,H-25,'定妆原画由 ImageGen 生成，模型画面来自 Blender 离线渲染。衣发与持械姿势均为静态造型。',15,muted,limit=900)
        self.words(W-M,H-25,f'{num:02}    /    {PAGES:02}',13,self.text,'Helvetica-Bold','right')
        self.pdf.showPage()

    def header(self,n,i):
        sig=ROLES[n].split(' · ')[0]
        name=chapter(n)
        self.page(key(n,i),name if i==0 else LABELS[i],int(i!=0),i==1)
        self.mark(M,42,38,SEALS[order.index(n)])
        self.words(M+52,42,name,48,self.text,HAND)
        x=M+70+measure(HAND,name,48)
        self.box(x,27,1,30,self.line)
        self.words(x+18,43,sig,27,self.gold,HAND)
        self.words(x+85,44,' '.join(n.upper()),13,self.mute,ROMAN)
        for j,(u,title) in enumerate(zip((809,954,1094),LABELS)):
            self.words(u,43,title,17,self.gold if j==i else self.mute,CJK,'middle')
            if i==j:self.box(u-18,78,36,2.4,self.gold)
            self.link(key(n,j),u-66,17,132,59)
        self.rule(78)

    def cover(self):
        self.page('home',TITLE)
        self.words(M,68,'胧月',79,GOLD,HAND)
        self.box(214,39,1,60,self.line)
        self.words(238,71,'人物志',52,SNOW,HAND)
        self.words(W-M,52,'O B O R O    /    0 2',15,GOLD,'Helvetica-Bold','right')
        self.words(W-M,86,'原画与 Blender 造型对照',21,SNOW,CJK,'right')
        gap=8
        w=(WIDTH-3*gap)/4
        for i,n in enumerate(order):
            x=M+i*(w+gap)
            self.photo(dst(n,'Close'),x,133,w,370,1016,True,3)
            self.mark(x+6,550,32,SEALS[i])
            self.words(x+52,549,chapter(n),40,SNOW,HAND)
            self.words(x+6,592,' '.join(n.upper()),12.5,FOG,ROMAN)
            self.words(x+w-9,592,f'{2+3*i:02}',14,GOLD,'Helvetica-Bold','right')
            self.link(key(n),x,133,w,477)
        self.finish()

    def portrait(self,n):
        self.header(n,0)
        gh=448
        a=dimension(master(n))
        # The Tengu drawing is wider than the other three. Neither crop
        # the outer primaries nor force its aspect to match the other poses.
        height=min(gh,((WIDTH-10)/2)*a[1]/a[0])
        y=116+(gh-height)/2
        for i,(label,src) in enumerate([('定妆原画',master(n)),('Blender 高模',dst(n,'Key-Art'))]):
            w=(WIDTH-10)/2
            x=M+i*(w+10)
            self.words(x,y-20,label,17,GOLD)
            self.photo(src,x,y,w,height,1460,False,3)
        self.words(M,593,NOTES[n][0],18,SNOW,limit=WIDTH)
        self.finish(n)

    def objects(self,n):
        self.header(n,1)
        rows=[(master(n,'Turnaround'),master(n,'Props')),(dst(n,'Turnaround'),dst(n,'Catalog'))]
        left=157
        right=W-M
        def aspect(path):
            w,h=dimension(path)
            return w/h
        col=max(aspect(t[0]) for t in rows)
        prop=max(aspect(t[1]) for t in rows)
        h=min(229,(right-left-12)/(col+prop))
        w,l=col*h,prop*h
        x=left+.5*(right-left-w-l-12)
        for i,(pose,gear) in enumerate(rows):
            mid=213+i*241
            y=mid-h/2
            self.words(M,mid-16,'原画' if not i else 'Blender',21,INK,CJK)
            self.words(M,mid+16,'本体三视图',16,self.mute)
            self.words(M,mid+41,'兵装拆件',16,self.mute)
            self.photo(pose,x,y,w,h,1640,False,3)
            self.photo(gear,x+w+12,y,l,h,1132,False,3)
        self.words(M,593,NOTES[n][1],18,INK,limit=WIDTH)
        self.finish(n)

    def details(self,n):
        self.header(n,2)
        gap=12
        w=(WIDTH-2*gap)/3
        for i,(label,title,body) in enumerate(NOTES[n][2]):
            x=M+i*(w+gap)
            self.photo(dst(n,label),x,103,w,339,1104,True,3)
            self.words(x,487,title,28,SNOW)
            self.caption(x,536,w-8,body)
        self.finish(n)

    def scale(self):
        self.page('scale','同尺站姿')
        self.words(M,45,'同尺站姿',29,SNOW)
        self.words(W-M,46,'正交相机拍摄，保留头饰与鞋履。下方标注站姿模型的总高度。',17,FOG,CJK,'right')
        self.photo(SHOW/'Scale-Front.png',M,90,WIDTH,468,2384,False,3)
        info=json.loads((ART/'Inventory.json').read_text(encoding='utf-8'))['subjects']
        heights={k['id']:k['scenes']['studio']['cage_mm'][2:] for k in info}
        for x,n in zip((198,395,625,927),('Sakuya','Tengu','Akaki','Raijin')):
            a,b=heights[n]
            cm=(b-a)/10.
            self.words(x,589,f'{chapter(n)}    {cm:.1f} cm',18,GOLD,CJK,'middle')
            self.link(key(n),x-90,565,180,48)
        self.finish()

    def run(self):
        self.cover()
        for n in order:
            self.portrait(n)
            self.objects(n)
            self.details(n)
        self.scale()
        self.pdf.save()
        print('Images',len(self.pics),'links',self.links,flush=True)

def check_book(path):
    doc=PdfReader(path,strict=True)
    assert len(doc.pages)==PAGES
    links=0
    targets=set()
    refs={p.indirect_reference.idnum for p in doc.pages}
    for i,page in enumerate(doc.pages):
        assert tuple(page.mediabox)==(0,0,W,H)
        text=page.extract_text()
        assert '胧月' in text and '人物志' in text and '\ufffd' not in text,(i+1,text[:50])
        if i not in (0,PAGES-1):
            n=order[(i-1)//3]
            assert chapter(n) in text and LABELS[(i-1)%3] in text
        photos=page['/Resources']['/XObject']
        assert len(photos)==([4]+[2,4,3]*len(order)+[1])[i],(i+1,len(photos))
        for element in page.get('/Annots',[]):
            a=element.get_object()
            dest=a['/Dest'][0].idnum
            assert dest in refs and a['/Subtype']=='/Link'
            targets.add(dest)
            links+=1
    assert targets==refs
    assert links==4+9*3*len(order)+10,links
    print('Checked',path.name,len(doc.pages),'pages',links,'links',len(targets),'destinations',path.stat().st_size,'bytes')

def main():
    PATH.parent.mkdir(parents=True,exist_ok=True)
    tmp=BASE/'tmp/pdfs'
    tmp.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='proof-',dir=tmp) as home:
        folder=Path(home)
        path=folder/PATH.name
        Folio(folder,path).run()
        check_book(path)
        path.replace(PATH)
if __name__=='__main__':main()
