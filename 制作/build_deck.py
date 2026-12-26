import copy,math,cv2,numpy as np,os
from lxml import etree
from PIL import ImageFont
from pptx import Presentation
from pptx.util import Pt,Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE as M, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN as A, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
RED,CREAM,YEL,BLUE,GRN,BLK,GRY,WHT='E6161A','F9EBD0','FFF95F','4A9FF8','99C808','111111','333333','FFFFFF'
YH='Microsoft YaHei';SERIF='Source Han Serif SC Heavy';MT='Montserrat'
KX=960/1723;KY=540/1070
X=lambda p:(p-1)*KX
Y=lambda p:(p-5)*KY
prs=Presentation();prs.slide_width=Pt(960);prs.slide_height=Pt(540)
# --- keep two layouts, set theme
keep=[prs.slide_layouts[5],prs.slide_layouts[6]]
for l in list(prs.slide_layouts):
    if l not in keep: prs.slide_layouts.remove(l)
LAY=prs.slide_layouts[0];LAY.name='奶龙_标题+内容';prs.slide_layouts[1].name='空白'
for o in (prs.slide_master,*prs.slide_layouts):
    for s in o.placeholders:
        t=s.placeholder_format.type
        if 'TITLE' in str(t): s.left,s.top,s.width,s.height=[Pt(v) for v in(48,30,864,70)]
        elif 'BODY' in str(t): s.left,s.top,s.width,s.height=[Pt(v) for v in(48,120,864,360)]
        else:
            if o is prs.slide_master: s.top=Pt(504);s.height=Pt(26);s.width=Pt(216);s.left=Pt({'DATE':48,'FOOT':372,'SLID':696}[str(t).split('.')[-1][:4]])
            else: s._element.getparent().remove(s._element)
tp=[r.target_part for r in prs.slide_master.part.rels.values() if r.reltype.endswith('/theme')][0]
th=etree.fromstring(tp.blob);ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
th.set('name','奶龙撕纸风')
for k,v in dict(dk1=BLK,lt1=WHT,dk2=GRY,lt2=CREAM,accent1=RED,accent2=YEL,accent3=BLUE,accent4=GRN,accent5='F5A623',accent6='8A7355').items():
    e=th.find(f'.//a:{k}',ns); [e.remove(c) for c in list(e)]; etree.SubElement(e,qn('a:srgbClr')).set('val',v)
for f in('majorFont','minorFont'):
    e=th.find(f'.//a:{f}',ns);e.find('a:latin',ns).set('typeface',YH);e.find('a:ea',ns).set('typeface',YH);[x.set('typeface',YH) for x in e.findall('a:font',ns) if x.get('script')=='Hans']
tp._blob=etree.tostring(th,xml_declaration=True,encoding='UTF-8',standalone=True)
SCH={RED:'accent1',CREAM:'bg2',YEL:'accent2',BLUE:'accent3',GRN:'accent4',BLK:'tx1','8A7355':'accent6',GRY:'tx2',WHT:'bg1'}
def clr(h,a=None):
    e=etree.Element(qn('a:schemeClr'));e.set('val',SCH[h])
    if a is not None: etree.SubElement(e,qn('a:alpha')).set('val',str(int(a*100000)))
    return e
def fillx(h,a=None):
    f=etree.Element(qn('a:solidFill'));f.append(clr(h,a));return f
S=None
def shape(kind,x,y,w,h,fill=None,alpha=None,line=None,lw=1,rot=0,name=None,r=None,pt=False):
    if not pt:x,y,w,h=X(x),Y(y),w*KX,h*KY
    s=S.shapes.add_shape(kind,Pt(x),Pt(y),Pt(w),Pt(h));s.rotation=rot;s.shadow.inherit=False
    st=s._element.find(qn('p:style'));s._element.remove(st) if st is not None else 0
    sp=s._element.spPr
    for t in('a:ln','a:solidFill','a:noFill'):
        for e in sp.findall(qn(t)):sp.remove(e)
    g=sp.find(qn('a:prstGeom'));g.addnext(fillx(fill,alpha) if fill else etree.Element(qn('a:noFill')))
    ln=etree.Element(qn('a:ln'))
    if line: ln.set('w',str(int(lw*12700)));ln.append(fillx(line))
    else: etree.SubElement(ln,qn('a:noFill'))
    g.getnext().addnext(ln)
    if r is not None:s.adjustments[0]=r*KY/min(w,h)
    if name:s.name=name
    return s
def run(p,t,size,color,font=None,bold=False,spc=None,outline=None):
    r=p.add_run();r.text=t;q=r._r.get_or_add_rPr();q.set('lang','zh-CN');q.set('sz',str(int(size*100)));q.set('b','1' if bold else '0')
    if spc is not None:q.set('spc',str(int(spc*100)))
    if outline:
        ln=etree.SubElement(q,qn('a:ln'));ln.set('w',str(int(outline*12700)));ln.set('cmpd','dbl');ln.append(fillx(BLK));etree.SubElement(ln,qn('a:round'))
    q.append(fillx(color))
    font=font or YH
    if font:
        for t_ in('latin','ea'):etree.SubElement(q,qn('a:'+t_)).set('typeface',font)
def setup(tf,paras,size,color,lh,align,**k):
    tf.word_wrap=k.pop('wrap',True);tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
    tf.vertical_anchor=MSO_ANCHOR.TOP
    for i,t in enumerate(paras):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        p.alignment=align;p.line_spacing=Pt(lh);p.space_before=p.space_after=Pt(0);run(p,t,size,color,**k)
def text(t,x,yc,w,size,color=GRY,lines=1,lh=None,rot=0,align=A.LEFT,name=None,title=False,**k):
    """x,yc = left edge & vertical centre of the first line (video px); w in pt"""
    lh=lh or size*1.35;h=lh*lines;a=math.radians(rot)
    ax,ay=X(x),Y(yc)
    if align==A.RIGHT:ax-=w
    ax+=math.sin(a)*lh/2;ay-=math.cos(a)*lh/2
    cx=ax+math.cos(a)*w/2-math.sin(a)*h/2;cy=ay+math.sin(a)*w/2+math.cos(a)*h/2
    if title:
        s=S.shapes.title;s.left,s.top,s.width,s.height=[Pt(v) for v in(cx-w/2,cy-h/2,w,h)]
        S.shapes._spTree.append(s._element)
    else:s=S.shapes.add_textbox(Pt(cx-w/2),Pt(cy-h/2),Pt(w),Pt(h))
    s.rotation=rot;setup(s.text_frame,t if isinstance(t,list) else [t],size,color,lh,align,**k)
    s.name=name or (t if isinstance(t,str) else t[0])[:12];return s
F={0:ImageFont.truetype('fonts/Montserrat-Regular.ttf',1000),1:ImageFont.truetype('fonts/Montserrat-Bold.ttf',1000)}
def lat(t,x,yc,px,size,color=GRY,rot=0,bold=False,name=None,**k):
    w=px*KX/math.cos(math.radians(rot));spc=(w-F[bold].getlength(t)*size/1000)/len(t)
    return text(t,x,yc,w+size*1.5,size,color,rot=rot,font=MT,bold=bold,spc=round(spc,1),name=name or '英文-'+t[:14],**k)
def title(t,x,yc,size,w,rot=0,stroke=5,**k): return text(t,x,yc-5,w,size,WHT,rot=rot,title=True,bold=True,outline=stroke,name='标题',lh=size*1.3,wrap=False,**k)
def bar(t):return '|'.join(t)
def head(t,x,yc,size=20,color=BLK,rot=0,**k):return text(t,x,yc,len(t)*size+14,size,color,rot=rot,font=SERIF,**k)
def vert(t1,t2,xr,y,color=GRY,col=38.5):
    # two vertical columns, right to left
    w=col*KX;n=max(len(t1),len(t2));h=n*12.2+8
    s=S.shapes.add_textbox(Pt(X(xr)+7-2*w-1),Pt(Y(y)),Pt(2*w+1),Pt(h));bp=s.text_frame._txBody.bodyPr;setup(s.text_frame,[t1,t2],12,color,w,A.LEFT);bp.set('vert','eaVert');s.name='竖排文字'
def line(x1,y1,x2,y2,color,lw=1,name='分隔线'):
    c=S.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Pt(X(x1)),Pt(Y(y1)),Pt(X(x2)),Pt(Y(y2)))
    st=c._element.find(qn('p:style'));c._element.remove(st) if st is not None else 0
    ln=c.line._get_or_add_ln();ln.set('w',str(int(lw*12700)));ln.append(fillx(color));c.name=name
def side(y1,y2,x,top,bot,color=BLK,lc='8A7355'):
    lat('01',x-17,y1,26,12,color,bold=True,name='页码-起');lat('04',x-15,y2,30,12,color,bold=True,name='页码-止');line(x,top,x,bot,lc,.6)
T='ic/package/icons/outline/'
def icon(n,color):
    f=f'ic/{n}_{color}.png'
    if not os.path.exists(f):
        import cairosvg   # only for adding a new icon
        cairosvg.svg2png(bytestring=open(T+n+'.svg').read().replace('currentColor','#'+color).replace('stroke-width="2"','stroke-width="1.5"').encode(),write_to=f,output_width=256)
    return f
def disc(n,x,yc,rx,fill,ic,rot=0,scale=.95,name='图标',halo=None):
    r=rx*KX;shape(M.OVAL,X(x)-r,Y(yc)-r,2*r,2*r,fill,name=name+'底',pt=True);d=r*scale
    p=S.shapes.add_picture(icon(n,ic),Pt(X(x)-d/2),Pt(Y(yc)-d/2),Pt(d),Pt(d));p.rotation=rot;p.name=name+'-'+n
def trio(ns,x,y,fill,ic,rot,sp=53):
    a=math.radians(rot)
    for i,(n,r) in enumerate(zip(ns,(18.5,21.5,18.5))):
        d=sp*i;disc(n,x+d,y+d*KX*math.tan(a)/KY,r,fill,ic,rot,1.05)
# ---------- video + animation
P='http://schemas.openxmlformats.org/presentationml/2006/main'
def finish(clip,dur,anim,loop=False):
    """anim: subtype 4 bottom / 8 left / 2 right, or callable(shape)->subtype"""
    sl=S;ids=[0]
    def I():ids[0]+=1;return ids[0]
    vid=sl._v.shape_id
    old=sl._element.find(qn('p:timing'));sl._element.remove(old) if old is not None else 0
    root,main,o1,o2=I(),I(),I(),I()
    def eff(i,node,cls,pid,sub,delay,body,grp=''):
        return f'<p:par><p:cTn id="{i}" presetID="{pid}" presetClass="{cls}" presetSubtype="{sub}" fill="hold" {grp} nodeType="{node}"><p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst>{body}</p:childTnLst></p:cTn></p:par>'
    kids=eff(I(),'afterEffect','mediacall',1,0,0,f'<p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="{I()}" dur="{dur}" fill="hold"/><p:tgtEl><p:spTgt spid="{vid}"/></p:tgtEl></p:cBhvr></p:cmd>')
    if anim:
        ti=sl.shapes.title;rest=[s for s in sl.shapes if s.name not in('奶龙动作视频','定格背景') and s.shape_id!=ti.shape_id]
        grp=sl.shapes.add_group_shape(rest);grp.name='内容组合'
        sl.shapes._spTree.append(ti._element)
        cov=next(s for s in sl.shapes if s.name=='定格背景').shape_id
        kids+=eff(I(),'withEffect','entr',1,0,dur+150,f'<p:set><p:cBhvr><p:cTn id="{I()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{cov}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>')
        for s in (grp,ti):
            sub=anim(s) if callable(anim) else anim
            fx={8:'0-#ppt_w/2',2:'1+#ppt_w/2'}.get(sub,'#ppt_x');fy={4:'1+#ppt_h/2'}.get(sub,'#ppt_y');sid=s.shape_id
            b=f'<p:set><p:cBhvr><p:cTn id="{I()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>'
            for at,v in(('ppt_x',fx),('ppt_y',fy)):
                b+=f'<p:anim calcmode="lin" valueType="num"><p:cBhvr additive="base"><p:cTn id="{I()}" dur="500" decel="100000" fill="hold"/><p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl><p:attrNameLst><p:attrName>{at}</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst><p:tav tm="0"><p:val><p:strVal val="{v}"/></p:val></p:tav><p:tav tm="100000"><p:val><p:strVal val="#{at}"/></p:val></p:tav></p:tavLst></p:anim>'
            kids+=eff(I(),'withEffect','entr',2,sub,dur-130,b,'grpId="0"' if s._element.tag==qn('p:sp') else '')
    bl=''.join(f'<p:bldP spid="{s.shape_id}" grpId="0"'+(' animBg="1"' if not s.has_text_frame or not s.text_frame.text else '')+'/>' for s in sl.shapes if s.shape_id==sl.shapes.title.shape_id) if anim else ''
    bl=f'<p:bldLst>{bl}</p:bldLst>' if bl else ''
    rep=' repeatCount="indefinite"' if loop else ''
    xml=f'''<p:timing xmlns:p="{P}"><p:tnLst><p:par><p:cTn id="{root}" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="{main}" dur="indefinite" nodeType="mainSeq"><p:childTnLst><p:par><p:cTn id="{o1}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="{main}"/></p:cond></p:stCondLst><p:childTnLst><p:par><p:cTn id="{o2}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{kids}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq><p:video><p:cMediaNode vol="0" mute="1"><p:cTn id="{I()}"{rep} fill="hold" display="0"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{vid}"/></p:tgtEl></p:cMediaNode></p:video></p:childTnLst></p:cTn></p:par></p:tnLst>{bl}</p:timing>'''
    sl._element.append(etree.fromstring(xml))
def new(bg,clip=None):
    global S
    S=prs.slides.add_slide(LAY);im,rid=S.part.get_or_add_image_part(f'bg4/{bg}.jpg')
    b=etree.fromstring(f'<p:bg xmlns:p="{P}" xmlns:a="{ns["a"]}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><p:bgPr><a:blipFill dpi="0" rotWithShape="1"><a:blip r:embed="{rid}"/><a:srcRect/><a:stretch><a:fillRect/></a:stretch></a:blipFill><a:effectLst/></p:bgPr></p:bg>')
    S._element.cSld.insert(0,b)
    if clip:
        first=f'clip4/{clip}_first.jpg' if clip!='end' else f'bg4/{bg}.jpg'
        S._v=S.shapes.add_movie(f'clip4/{clip}.mp4',0,0,prs.slide_width,prs.slide_height,poster_frame_image=first,mime_type='video/mp4');S._v.name='奶龙动作视频'
        if clip!='end':
            c=S.shapes.add_picture(f'bg4/{bg}.jpg',0,0,prs.slide_width,prs.slide_height);c.name='定格背景'
# ===== 1
new(1)
shape(M.ROUNDED_RECTANGLE,430,565,1063,243,WHT,.7,r=30,name='标题底板')
text('Universal presentation template with fresh watercolor style',570,515,232,14,BLK,3,16.9,font=MT,name='英文说明')
title('大学生汇报模板',447,668,80,590,stroke=6)
text('丨通丨用丨汇丨报丨模丨板',483,777,430,18,BLK,spc=15.4,name='副标题')
text(['点击此处录入你的正文，文字凝聚你的想法，助力最终演示取得理想效果'],489,853,315,14,WHT,2,25.6,bold=True,name='说明')
s=shape(M.RECTANGLE,1064,826,326,66,BLK,name='报告人底');text('报告人：柚子ppt',1067,859,185,24,WHT,wrap=False)
shape(M.OVAL,490,936,70,69,GRN,name='绿色圆点');shape(M.RECTANGLE,504,937,232,49,BLK,name='小标题底');head('在此录入标题内容',506,962,16,WHT)
vert('把握生命里的每一秒','为自己赢得一个无悔的未来',1599,350,BLK);side(300,747,1628,347,710,WHT,WHT)
# ===== 2
new(2,'c2')
shape(M.ROUNDED_RECTANGLE,8,255,874,748,WHT,.82,r=110,name='内容底板')
title('内容导览',146,90,80,330,rot=9,stroke=6)
lat('OUTLINE',131,191,262,14,WHT,rot=12,bold=True)
for n,x,y,en,h,b in[('01.',61,372,'Click Here To Enter A Title','在此填写标题','点击这里录入文本标题\n留意字号与段落排布'),('02.',569,369,'Click Here To Input A Title','在此录入标题','点此添加文字标题\n关注字体大小及段落'),('03.',62,698,'Click Here To Add A Heading','此处填写标题','点击这里添加文字标题\n留意文字尺寸和段落'),('04.',577,695,'Click Here To Enter A Heading','在此键入标题','点击此处录入文字标题\n注意字号及段落布局')]:
    shape(M.OVAL,x-16,y-70,125,139,YEL,.95,BLUE,.5,name='序号底')
    lat(n,x+14,y,66,24,BLK,bold=True);text(en,x-1,y+85,190,9.5,GRY,font=MT);head(h,x-1,y+134,24);text(b.split('\n'),x-1,y+208,150,12,GRY,2,18.9)
# ===== sections
def sec(bg,clip,n,en,body,sub,v1,v2):
    new(bg,clip)
    text(en,835,386,230,12,GRY,font=MT,spc=-.3);title('填写标题',830,474,54,235)
    text(n,1326,466,130,78,WHT,bold=True,outline=6,lh=94,name='章节编号',wrap=False)
    shape(M.RECTANGLE,844,541,68,4,GRN,name='绿色短线')
    text(body,839,601,366,12,GRY,4,18.9,name='正文');head(sub,857,828,24)
    vert(v1,v2,1580,376);side(336,781,1610,372,745)
sec(3,'c3','01','CLICK HERE  TO  ENTER A TITLE','点击此处录入你的正文，文字凝聚着你的想法，以取得更好的演示效果，请尽量简明扼要地阐述观点；可根据需要酌情增减文字，以便观众准确理解您传达的信息。你的正文已简洁明了、字字珠玑，但信息较为繁杂，仍需更多文字来表述；','轻点此处填入标题内容','珍惜生命中的每一刻','为未来留一个不遗憾的注脚')
# ===== 4
new(4,'sword')
title(bar('在此填写标题'),85,162,40,430);lat('Click Here To Enter A Title',98,253,527,12,BLK)
shape(M.ROUNDED_RECTANGLE,25,322,865,621,WHT,.66,r=95,name='内容底板')
s=shape(M.ROUNDED_RECTANGLE,8,290,137,53,BLUE,r=27,name='标签底');text('填写正文',34,317,60,12,BLK)
line(70,612,432,612,BLUE,1);line(504,612,865,612,BLUE,1)
for n,x,y,h,b in[('01',64,402,'填写小标题','点击此处录入你的正文，文字凝聚着你的想法，以取得更好的演示效果。'),('02',506,402,'加入小标题','在此键入你的正文，文字是你思路的提炼，有助于演示取得理想成效。'),('03',60,704,'拟写小标题','轻点这里填写你的正文，文字体现你的思考精髓，让最终展示更加出色。'),('04',502,704,'设置小标题','点选此处输入你的正文，文字是你观点的浓缩，为达到理想的发布效果。')]:
    lat(n,x,y,46,22,BLK,bold=True);head(h,x+74,y,20);text(b,x+74,y+66,164,12,GRY,3,20.9 if 0 else 18.9,spc=.2)
# ===== 5
def tilt(t,en,x,y,rot,ex,ey,epx,w=430):
    title(bar(t),x,y,40,w,rot=rot);lat(en,ex,ey,epx,12,BLK,rot=rot)
new(5,'tilt');tilt('这里添加标题','Click Here To Input A Title',710,183,-10,730,250,520)
for x,y,h,b in[(938,350,'点击添加小标题','点击此处录入你的正文，文字凝聚你的想法。'),(865,569,'点选添加小标题','在此键入你的正文，文字是你思路的提炼。'),(780,797,'点击加入小标题','轻点这里填写你的正文，文字体现你的思考精髓。')]:
    head(h,x,y,24,rot=-10);text(b,x+7,y+65,340,14,GRY,rot=-10)
# ===== 6
sec(3,'sec','02','CLICK HERE  TO  INPUT A TITLE','在此键入你的正文，文字是你思路的提炼，有助于演示取得理想成效，请力求言简意赅地表达观点；可按需适当增删文字，让观众能准确领会你传递的信息。正文虽已精炼简明、字字珠玑，但信息错综复杂，需要更多文字加以说明；','点击此处添加标题内容','用好生命里的每分每秒','给自己一个无怨无悔的明天')
# ===== 7
new(4,'sword')
title(bar('此处拟定标题'),38,78,40,430);lat('Click Here To Add A Heading',9,142,560,12,WHT)
for a0,a1 in((270,347),(10,90)):
    a=shape(M.ARC,496-293,575-323,586,646,None,line=BLUE,lw=1,name='弧线')
    av=a._element.spPr.find(qn('a:prstGeom')).find(qn('a:avLst'));[av.remove(c) for c in list(av)]
    for n_,v_ in(('adj1',a0),('adj2',a1)):g_=etree.SubElement(av,qn('a:gd'));g_.set('name',n_);g_.set('fmla',f'val {v_*60000}')
c=shape(M.ROUND_2_SAME_RECTANGLE,(X(0)+X(598))/2-(Y(718)-Y(427))/2,(Y(427)+Y(718))/2-(X(598)-X(0))/2,Y(718)-Y(427),X(598)-X(0),CREAM,rot=90,name='中心卡片',pt=True);c.adjustments[0]=.4
head('单击填写小标题',37,518,20);text('点击此处录入你的正文，文字凝聚想法，请尽量言简意赅地表达观点。',37,585,274,12,GRY,2,18.9)
for x,y,h,b,al,ic,ix,iy,r,fc,co in[(7,203,'增添小标题','点击此处录入你的正文，请尽量简明扼要地表达观点',1,'rocket',436,279,58,CREAM,RED),(735,233,'填写小标题','在此键入你的正文，请力求言简意赅地陈述观点',0,'address-book',670,310,58,CREAM,RED),(848,482,'加入小标题','轻点这里填写你的正文，请用简练语言阐述观点',0,'message',788,567,58,None,CREAM),(749,745,'拟写小标题','点选此处输入你的正文，请简明扼要表达观点',0,'target-arrow',687,850,58,CREAM,RED),(7,788,'设置小标题','在此编辑你的正文，请尽量精炼地阐述观点',1,'tools',437,874,58,CREAM,RED)]:
    shape(M.ROUNDED_RECTANGLE,x,y,366,207,WHT,.7,r=25,name='卡片')
    if al: head(h,x+330,y+37,20,align=A.RIGHT);text(b,x+330,y+103,170,12,GRY,2,18.9,align=A.RIGHT)
    else: head(h,x+22,y+37,20);text(b,x+22,y+103,176,12,GRY,2,18.9)
    disc(ic,ix,iy,r,fc,co)
# ===== 8
new(5,'tilt');tilt('在此填写标题','Click Here To Enter A Heading',597,190,-12,724,252,440)
R=-12
head('点击添加小标题',936,300,24,GRY,rot=R);text('点击此处录入你的正文，文字凝聚你的想法，以取得更好的演示效果，请尽量简明扼要地阐述观点；可根据需要酌情增减文字，便于观众准确理解你传达的信息。',936,375,374,12,GRY,3,19,rot=R)
line(1192,521,1247,806,BLUE,1)
for x,y,n,h,b in[(860,602,'25,457','增添小标题','为了最终演示取得理想成效，请尽量简明扼要。'),(1382,487,'23,457','拟定小标题','为达到理想的发布效果，请尽量言简意赅。')]:
    lat(n,x,y,150,28,BLUE,rot=R);head(h,x+18,y+80,20,GRY,rot=R);text(b,x+31,y+148,116,14,GRY,3,21.7,rot=R)
# ===== 9
sec(3,'sec','03','CLICK HERE  TO  ADD A HEADING','轻点这里填写你的正文，文字体现你的思考精髓，让最终展示更加出色，请尽量精炼地陈述观点；可酌情调整文字篇幅，便于观众准确把握你要传达的内容。你的正文已然简明扼要、句句精炼，但信息纷繁，还需更多文字来阐述；','在此键入标题内容','用这生命中的每一秒','给自己一个不后悔的未来')
# ===== 10
new(4,'sword')
title(bar('这里填写标题'),41,110,40,430);lat('Click Here To Enter A Title',28,186,527,12,BLK)
trio(['rocket','address-book','message'],61,287,CREAM,RED,0)
head('点选添加小标题',479,268,20,WHT)
text('点击此处录入你的正文，文字凝聚你的想法，以取得更好的演示效果，请尽量简明扼要地阐述观点；',747,490,112,12,WHT,6,18.9,spc=1.4)
cd=CategoryChartData();cd.categories=['类别 1','类别 2','类别 3','类别 4'];cd.add_series('数值',(80,46,35,27))
gf=S.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED,Pt(X(30)),Pt(Y(305)),Pt((770-30)*KX),Pt((835-305)*KY),cd);gf.name='条形图(可编辑数据)'
ch=gf.chart;ch.has_legend=False;ch.has_title=False;ch.font.size=Pt(14);ch.font.color.rgb=RGBColor.from_string(WHT);ch.font.name=YH
v=ch.value_axis;v.minimum_scale=0;v.maximum_scale=100;v.major_unit=20;v.format.line.fill.background();v.major_gridlines.format.line.color.rgb=RGBColor.from_string(CREAM);v.major_gridlines.format.line.width=Pt(.75);v.major_tick_mark=ch.category_axis.major_tick_mark=-4142
v.tick_labels.font.bold=True;v.tick_labels.font.size=Pt(14)
ch.category_axis.format.line.color.rgb=RGBColor.from_string(CREAM)
pl=ch.plots[0];pl.gap_width=350;f=pl.series[0].format.fill;f.solid();f.fore_color.rgb=RGBColor.from_string(CREAM)
C='http://schemas.openxmlformats.org/drawingml/2006/chart'
lay=etree.fromstring(f'<c:layout xmlns:c="{C}"><c:manualLayout><c:layoutTarget val="inner"/><c:xMode val="edge"/><c:yMode val="edge"/><c:x val="{112/740:.4f}"/><c:y val="{15/530:.4f}"/><c:w val="{589/740:.4f}"/><c:h val="{450/530:.4f}"/></c:manualLayout></c:layout>')
pa=ch._chartSpace.find('.//{%s}plotArea'%C);o=pa.find('{%s}layout'%C)
if o is not None:pa.remove(o)
pa.insert(0,lay)
# ===== 11 / 14
I4=[['rocket','address-book','message'],['target-arrow','tools','slideshow'],['list-details','first-aid-kit','file-text'],['pencil','news','briefcase']]
def four(col,rot,cells,lines,ic=CREAM):
    for l in lines:line(*l,BLUE,1)
    for ns_,(x,y,h,b) in zip(I4,cells):
        trio(ns_,x,y,col,ic,rot);head(h,x-8,y+71,20,rot=rot);text(b,x+3,y+140,155,12,GRY,3,19.2,rot=rot,spc=.3)
new(5,'tilt');tilt('此处录入标题','Click Here To Input A Title',602,122,0,595,177,527)
four(RED,-8.7,[(862,299,'拟写小标题','在此编辑你的正文内容，文字承载你的核心想法，使最终演示更为出彩。'),(1315,217,'增添小标题','请在此处填写正文，文字凝练你的见解，令成品演示更具效果。'),(913,639,'设置小标题','点击这里写入你的正文，文字是你思想的升华，帮助演示达到预期效果。'),(1365,558,'拟定小标题','于此输入你的正文内容，文字展现你的思考脉络，以取得更好的演示效果。')],[(1181,181,1223,486),(1227,519,1270,824)])
# ===== 12
sec(3,'sec','04','CLICK HERE  TO  ENTER A TITLE','点选此处输入你的正文，文字是你观点的浓缩，为达到理想的发布效果，请用简练的语言阐述观点；可依实际增减文字，帮助观众清晰理解你传达的信息。正文已做到简明扼要、字字精辟，但信息错综，需要更多文字来表述；','点这里添加标题内容','把握生命里的每一秒','为自己赢得一个无悔的未来')
# ===== 13
new(4,'sword')
t13=cv2.imread('T13.jpg')
def cut(cx,cy,rx,ry,ball,out):
    im=t13[cy-ry:cy+ry,cx-rx:cx+rx].astype(int);b,g,r=im[...,0],im[...,1],im[...,2]
    al=np.clip((g/(r+1)-.32)/.28,0,1); al[(b>g*1.02)]=0; al=np.maximum(al,np.clip((175-r)/40,0,1))
    yy,xx=np.mgrid[0:2*ry,0:2*rx];al[((xx-rx)/(rx-3))**2+((yy-ry)/(ry-3))**2>1]=0
    al[((xx+cx-rx-ball[0])/40)**2+((yy+cy-ry-ball[1])/40)**2<1]=0
    k=(al>.5).astype(np.uint8);n,lb,st,_=cv2.connectedComponentsWithStats(k);m=lb==(1+np.argmax(st[1:,4]));m=cv2.dilate(m.astype(np.uint8),np.ones((3,3)))
    al=al*m;o=np.dstack([im,al*255]).astype(np.uint8);cv2.imwrite(out,cv2.resize(o,(int(2*rx*1.105*4),2*ry*4),interpolation=cv2.INTER_CUBIC))
    q=S.shapes.add_picture(out,Pt(X(cx-rx)),Pt(Y(cy-ry)),Pt(2*rx*KX),Pt(2*ry*KY));q.name='奶龙小图(可替换)'
head('点击加入小标题',24,226,24,WHT);text('点击此处录入你的正文，文字凝聚你的想法，以取得更好的演示效果，请尽量言简意赅地阐述观点；可根据需要适当增减文字，便于观众准确领会你传达的信息。',24,290,412,14,WHT,3,22)
for n,cx,cy,bx,by,hx,hy,h,b in[('1',137,612,70,627,238,568,'填写小标题','单击这里编辑正文，文字是你理念的高度概括，有助于演示取得理想成效。'),('2',175,814,111,829,280,770,'加入小标题','在此处撰写你的正文，文字凝聚着你的想法，让最终展示更加出色。')]:
    shape(M.OVAL,cx-72,cy-72,144,144,None,line=BLUE,lw=1,name='图片圆框');cut(cx,cy,72,72,(bx,by),f'cut{n}.png')
    shape(M.OVAL,bx-37,by-37,74,74,WHT,.6,BLUE,1.2,name='序号底')
    text(n,bx-37,by,74*KX,24,WHT,align=A.CENTER,rot=-11,font=MT,name='序号')
    head(h,hx,hy,24,WHT,rot=-11);text(b,hx+12,hy+64,362,14,WHT,2,21.8,rot=-11)
title(bar('此处填写标题'),1150,325,30,340,rot=16);lat('Click Here To Add A Heading',1206,438,465,12,BLK,rot=16)
# ===== 14
new(5,'tilt');tilt('在此录入标题','Click Here To Enter A Heading',625,112,0,628,179,545)
four(BLUE,-12,[(938,318,'设置小标题','轻触此处录入正文，文字是你思路的提炼，为达到理想的发布效果。'),(1312,229,'增添小标题','点这里填入你的正文，文字体现你的思考精髓，使最终演示更为出彩。'),(924,680,'拟定小标题','点击此处录入你的正文，文字凝聚着你的想法，以取得更好的演示效果。'),(1297,584,'填写小标题','在此键入你的正文，文字是你思路的提炼，有助于演示取得理想成效。')],[(1234,181,1291,484),(833,636,894,929),(1219,537,1281,838)],WHT)
# ===== 15
new(15,'end')
text('Universal presentation template with fresh watercolor style',128,297,184,11,BLK,3,13.3,font=MT,name='英文说明')
title('感谢您的观看',118,435,66,420,stroke=6)
text('小丨清丨新丨通丨用丨汇丨报丨模丨板',128,548,400,18,BLK,spc=4.5,name='副标题')
text('在此键入你的正文，文字是你思路的提炼，让最终展示更为出色',121,631,256,12,GRY,2,21.6)
shape(M.OVAL,X(157)-17.7,Y(759)-17.7,35.4,35.4,BLUE,name='蓝色圆点',pt=True);text('报告人：柚子ppt',167,773,135,16,BLK,wrap=False)
head('点击这里添加标题内容',125,897,16);head('点这里添加标题内容',1152,843,16)
vert('用好生命里的每分每秒','给自己一个无怨无悔的明天',1537,478);side(439,884,1567,475,850)
# ----- timing
import subprocess
D={c:int(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'clip4/{c}.mp4']))*1000) for c in['c2','c3','sword','tilt','sec','end']}
plan={2:('c2',4),3:('c3',4),4:('sword',2),5:('tilt',8),6:('sec',4),7:('sword',4),8:('tilt',8),9:('sec',4),10:('sword',2),11:('tilt',2),12:('sec',4),13:('sword',lambda s:2 if s.name=='标题' or s.name.startswith('英文') else 8),14:('tilt',4),15:('end',None)}
for i,sl in enumerate(prs.slides,1):
    S=sl
    if i in plan:
        c,a=plan[i];sl._v=next(s for s in sl.shapes if s.name=='奶龙动作视频');finish(c,D[c],a,loop=i==15)
t=etree.fromstring('''<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" xmlns:p="%s"><mc:Choice xmlns:p15="http://schemas.microsoft.com/office/powerpoint/2012/main" Requires="p15"><p:transition spd="slow"><p15:prstTrans prst="airplane"/></p:transition></mc:Choice><mc:Fallback><p:transition spd="slow"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>'''%P)
S._element.find(qn('p:timing')).addprevious(t)
prs.core_properties.title='大学生汇报模板（奶龙版）';prs.core_properties.author=''
os.makedirs('out',exist_ok=True);prs.save('out/deck.pptx');print('out/deck.pptx')
