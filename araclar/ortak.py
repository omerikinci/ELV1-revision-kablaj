"""Ortak çizim yardımcıları (ELV1 revision konnektör kütüphanesi).

Drawing: draw.io hücreleri üretir (cell/rect/circle/label/path/marker/socket/square).
graph(): boş mxGraphModel. port()/lead()/stub()/pinrow(): kablo bağlanabilen terminaller.
İlk bölüm ilk 4 konnektörün (DEGSON, CONNFLY, XT60, KLS) üreticisidir; face/front/side/sch
fonksiyonları o parçalara özeldir, örnek olarak okunabilir.
"""
import base64
import copy
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import zlib

OUT = Path('/Users/salih/Documents/GitHub/ELV1-revision/docs')
TMP = Path('/tmp/elv1-connectors')
INK, LIGHT, METAL = '#161616', '#f1f1f1', '#bcbcbc'
VIEWS = ['Üst görünüş (eşleşme yüzü)', 'Ön görünüş', 'Yan görünüş', 'Bağlantı sembolü']

deg_f = 'https://asset.conrad.com/media10/add/160267/c1/-/en/001620325DS01/karta-katalogowa-1620325-degson-obudowa-zlacza-pin-meskiego-na-kabel-2edgk-ilosc-pinow-9-wymiary-siatki-5-mm-2edgk-50-09p-14-00ah-100-100-szt.pdf'
deg_m = 'https://degson-zlacza.pl/PDF/2edgvc-5.08.pdf'
conn = 'https://en.connfly.com/static/upload/file//DS1066.pdf'
kls = 'https://www.klsconnector.com/wp-content/uploads/20220615112531L-KLS1-XL4-2.00.pdf'
xt = 'https://www.tme.eu/Document/2d152ced3b7a446066e6c419d84bb460/XT60+SPEC.pdf'
parts = [
    ('DEGSON', '2EDGK-5.08-02P-13-00AH', 'Kablo tipi vidalı fiş', '2 • 5,08 mm', deg_f),
    ('DEGSON', '2EDGVC-5.08-02P-13-00AH', 'Dikey PCB, erkek kontak', '2 • 5,08 mm', deg_m),
    ('CONNFLY', 'I-DS1066-SCW003', 'Kablo tipi krimp gövde', '1×3 • 2,00 mm', conn),
    ('CONNFLY', 'DS1066-3MVW6X', 'Dikey THT, erkek kontak', '1×3 • 2,00 mm', conn),
    ('AMASS', 'XT60-F', 'Kablo tipi, dişi lehim kontağı', '2 • 7,20 mm', xt),
    ('AMASS', 'XT60-M', 'Kablo tipi, erkek lehim kontağı', '2 • 7,20 mm', xt),
    ('KLS', 'L-KLS1-XL4-2.00-2X10-H', 'Kablo tipi kilitli krimp gövde', '2×10 • 2,00 mm', kls),
    ('KLS', 'L-KLS1-XL4-2.00-2X10-S', 'Dikey THT, erkek kontak', '2×10 • 2,00 mm', kls),
]

def graph():
    model = ET.Element('mxGraphModel', grid='1', gridSize='10', guides='1', connect='1',
                       arrows='1', page='1', pageScale='1', pageWidth='1120', pageHeight='885')
    root = ET.SubElement(model, 'root')
    ET.SubElement(root, 'mxCell', id='0')
    ET.SubElement(root, 'mxCell', id='1', parent='0')
    return model, root

class Drawing:
    def __init__(self, root, parent, prefix):
        self.root, self.parent, self.prefix = root, parent, prefix
        self.count = 0

    def cell(self, x, y, w, h, style, value='', port=None, tooltip=None):
        self.count += 1
        id_ = f'{self.prefix}-{self.count}'
        container = self.root
        attributes = {'id': id_, 'value': value}
        if port is not None:
            container = ET.SubElement(self.root, 'object', id=id_, label=value, terminal=port,
                                      tooltip=tooltip or f'Pin {port}')
            attributes = {}
        cell = ET.SubElement(container, 'mxCell', attributes, vertex='1', parent=self.parent,
                             style=style, connectable='1' if port is not None else '0')
        ET.SubElement(cell, 'mxGeometry', x=str(x), y=str(y), width=str(w), height=str(h), **{'as':'geometry'})
        return id_

    def rect(self, x,y,w,h, fill='#ffffff', stroke=INK, extra='', port=None):
        return self.cell(x,y,w,h,f'rounded=0;strokeColor={stroke};fillColor={fill};{extra}',port=port)

    def circle(self,x,y,d,fill='#ffffff'):
        self.cell(x-d/2,y-d/2,d,d,f'ellipse;strokeColor={INK};fillColor={fill};')

    def label(self,x,y,w,h,value,size=11,align='center',bold=False,color=INK,link=None):
        id_ = self.cell(x,y,w,h,f'text;html=1;align={align};verticalAlign=middle;spacing=0;'
                            f'whiteSpace=wrap;fontFamily=Helvetica;fontSize={size};fontColor={color};'
                            f'fontStyle={1 if bold else 0};',value)
        if link:
            cell = self.root[-1]
            self.root.remove(cell)
            wrapper = ET.SubElement(self.root,'object',id=id_,label=value,link=link)
            for key in ('id','value'):
                del cell.attrib[key]
            wrapper.append(cell)

    def path(self,points,fill='none',closed=False):
        x,y = (min(p[i] for p in points) for i in range(2))
        w,h = (max(max(p[i] for p in points)-origin,1) for i,origin in enumerate((x,y)))
        shape = ET.Element('shape', w=str(w), h=str(h), aspect='variable', strokewidth='inherit')
        fore = ET.SubElement(shape,'foreground')
        path = ET.SubElement(fore,'path')
        for i,(px,py) in enumerate(points):
            ET.SubElement(path,'move' if i==0 else 'line',x=str(px-x),y=str(py-y))
        if closed:
            ET.SubElement(path,'close')
        ET.SubElement(fore,'stroke' if fill=='none' else 'fillstroke')
        compressor = zlib.compressobj(wbits=-15)
        data = base64.b64encode(compressor.compress(ET.tostring(shape))+compressor.flush()).decode()
        self.cell(x,y,w,h,f'shape=stencil({data});strokeColor={INK};fillColor={fill};')

    def marker(self, x,y,down=True):
        sy = 1 if down else -1
        self.path([(x-4,y),(x+4,y),(x,y+5*sy)], INK, True)

    def socket(self,x,y,size=12):
        self.rect(x-size/2,y-size/2,size,size)
        self.rect(x-size/2+2,y-size/2+2,size-4,size-4, LIGHT)

    def square(self,x,y,size=6):
        self.rect(x-size/2,y-size/2,size,size,METAL)

def face(d, i):
    male = i % 2 == 1
    if i < 2:
        if male:
            d.rect(60,23,112,78,LIGHT)
            d.path([(66,34),(166,34),(166,88),(159,88),(151,93),(139,95),(127,93),
                    (119,88),(113,88),(105,93),(93,95),(81,93),(73,88),(66,88)],'#ffffff',True)
            for x in (93,139):
                d.rect(x-8,23,16,11)
                d.circle(x,62,24,LIGHT)
                d.square(x,62,8)
        else:
            d.path([(68,44),(72,38),(81,33),(93,31),(105,33),(114,38),(118,38),(127,33),
                    (139,31),(151,33),(160,38),(164,44),(164,94),(68,94)],LIGHT,True)
            d.path([(68,78),(164,78)])
            d.path([(76,81),(94,81),(94,90),(76,90)],'#ffffff',True)
            for x in (93,139):
                d.circle(x,62,28)
                d.circle(x,62,18,LIGHT)
        # Keep the socket-shaped wall below, and the plug's matching lobes above.
        # The two drawings share contact coordinates but are opposite mating views.
        for x,label in zip((93,139),('B','A') if male else ('A','B')):
            d.label(x-10,101,20,15,label)
    elif i < 4:
        if male:
            d.path([(58,41),(70,41),(70,48),(162,48),(162,41),(174,41),(174,97),(58,97)],LIGHT,True)
            d.rect(65,53,102,37)
            for x in (72,160):
                d.rect(x-5,53,10,10,LIGHT)
            for x in (88,116,144):
                d.square(x,73,7)
        else:
            d.path([(60,44),(172,44),(172,86),(161,95),(71,95),(60,86)],LIGHT,True)
            for x in (68,164):
                d.rect(x-5,42,10,9)
            for x in (88,116,144):
                d.socket(x,73,17)
        for x,label in zip((88,116,144),('3','2','1') if male else ('1','2','3')):
            d.label(x-9,20,18,14,label)
            if label=='1':
                d.marker(x,35)
    elif i < 6:
        pts = [(78,49),(99,24),(133,24),(154,49),(154,160),(78,160)]
        d.path(pts,LIGHT,True)
        inner = [(85,51),(103,31),(129,31),(147,51),(147,153),(85,153)]
        d.path(inner,'#ffffff',True)
        d.rect(98,86,36,11,LIGHT)
        d.rect(134 if male else 85,89,13,5,LIGHT)
        for y,label in ((61,'−'),(123,'+')):
            d.circle(116,y,37, LIGHT)
            d.circle(116,y,29, '#ffffff' if not male else METAL)
            if male:
                d.circle(116,y,23, METAL)
                d.path([(106,y),(126,y)])
                d.path([(116,y-10),(116,y+10)])
            else:
                d.circle(116,y,24, '#ffffff')
            d.label(160,y-10,24,20,label,16,bold=True)
    else:
        first, spacing, row1, row2 = 45,23,57,80
        if male:
            d.rect(22,27,253,78,LIGHT)
            d.path([(30,34),(267,34),(267,91),(261,98),(36,98),(30,91)],'#ffffff',True)
            d.rect(103,105,92,8,LIGHT)
            d.rect(258,99,8,7)
        else:
            d.path([(21,36),(276,36),(276,87),(267,98),(30,98),(21,87)],LIGHT,True)
            for x in (21,276):
                d.rect(x-5,81,10,12,LIGHT)
            d.rect(81,98,134,23,LIGHT)
            d.rect(95,98,106,15)
        for n in range(10):
            x = first+n*spacing
            if male:
                d.square(x,row1,6)
                d.square(x,row2,6)
            else:
                d.rect(x-4,37,8,7)
                d.rect(x-4,91,8,7)
                d.socket(x,row1,12)
                d.socket(x,row2,12)
            col = 9-n if male else n
            d.label(x-11,8,22,15,str(kls_pin(col,False)),10)
            d.label(x-11,119,22,15,str(kls_pin(col,True)),10)
        d.marker(252 if male else 45,113)

def feet(d, centers, top, length, width=7):
    for x in centers:
        r = width / 2
        d.path([(x-r,top),(x+r,top),(x+r,top+length-4),
                (x+r-1.5,top+length),(x-r+1.5,top+length),
                (x-r,top+length-4)],METAL,True)


def front(d,i):
    if i==0:
        d.rect(66,29,100,133,LIGHT)
        d.rect(66,34,100,8)
        d.path([(71,88),(71,51),(110,51),(110,91),(117,91),(117,51),
                (161,51),(161,88)])
        for x in (91,141):
            d.socket(x,120,30)
        d.path([(66,150),(166,150)])
        d.path([(66,156),(166,156)])
    elif i==1:
        d.path([(60,37),(172,37),(172,133),(60,133)],LIGHT,True)
        d.rect(60,37,112,11)
        for x in (91,141):
            d.path([(x-18,84),(x-18,66),(x+18,66),(x+18,84),(x+8,84),
                    (x+8,133),(x-8,133),(x-8,84)],'#ffffff',True)
        feet(d,(91,141),133,32,9)
    elif i==2:
        d.path([(59,43),(173,43),(173,120),(164,137),(68,137),(59,120)],LIGHT,True)
        d.rect(67,34,98,9)
        d.path([(59,52),(173,52)])
        for x in (86,116,146):
            d.rect(x-9,64,18,52)
            d.rect(x-6,99,12,17,LIGHT)
        d.path([(68,126),(164,126)])
        d.marker(86,143,False)
    elif i==3:
        d.path([(54,43),(78,43),(78,68),(154,68),(154,43),
                (178,43),(178,133),(54,133)],LIGHT,True)
        d.path([(54,107),(178,107)])
        for x in (68,164):
            d.rect(x-6,75,12,24)
        for x in (84,116,148):
            feet(d,(x,),133,31)
            d.path([(x-3,68),(x-3,58),(x,54),(x+3,58),(x+3,68)],METAL,True)
        d.marker(148,169,False)
    elif i in (4,5):
        male=i==5
        seam=95 if male else 83
        d.path([(55,35),(177,35),(177,seam),(181,seam+7),(181,136),
                (175,143),(57,143),(51,136),(51,seam+7),(55,seam)],LIGHT,True)
        d.path([(55,42),(177,42)])
        d.path([(55,seam),(177,seam)])
        d.rect(65,seam+13,102,132-(seam+13))
        for y in (seam+19,seam+24,seam+29):
            d.path([(72,y),(95,y)])
        d.label(103,seam+14,61,18,'XT60-M' if male else 'XT60-F',11,bold=True)
        feet(d,(88,144),143,23,15)
    elif i==6:
        d.path([(23,54),(275,54),(282,62),(282,143),(16,143),(16,62)],LIGHT,True)
        for x in (45+23*n for n in range(10)):
            d.rect(x-4,55,8,35)
            d.rect(x-2,82,4,7,LIGHT)
        d.path([(87,143),(87,108),(101,108),(101,58),(197,58),(197,108),
                (211,108),(211,143)],'#ffffff',True)
        d.path([(87,124),(211,124)])
        d.path([(108,115),(108,71),(190,71),(190,115)])
        d.path([(254,143),(263,130),(272,143)])
    else:
        d.path([(19,50),(42,50),(42,74),(256,74),(256,50),
                (279,50),(279,139),(19,139)],LIGHT,True)
        d.path([(19,102),(279,102)])
        d.rect(91,79,116,24)
        d.rect(96,84,106,12,LIGHT)
        feet(d,tuple(45+23*n for n in range(10)),139,27,6)
        d.marker(252,116)


def side(d,i):
    if i==0:
        d.path([(48,29),(116,29),(116,71),(124,79),(151,85),(161,94),(155,98),
                (129,96),(124,109),(124,115),(185,115),(185,155),(115,155),
                (115,162),(48,162)],LIGHT,True)
        d.path([(56,34),(56,153),(110,153),(110,147),(185,147)])
        d.path([(56,97),(103,97),(103,115)])
        d.rect(174,126,11,16)
    elif i==1:
        d.path([(67,40),(78,37),(154,37),(154,133),(67,133)],LIGHT,True)
        d.path([(67,56),(154,56)])
        d.path([(132,37),(132,133)])
        d.rect(89,45,29,5)
        feet(d,(110,),133,32,9)
    elif i==2:
        d.path([(70,43),(169,43),(169,120),(122,120),(108,137),(70,137),
                (70,72),(58,57),(58,48),(70,48)],LIGHT,True)
        d.rect(74,34,86,9)
        d.path([(158,48),(158,115)])
        d.path([(70,74),(83,74),(83,125),(70,125)])
    elif i==3:
        d.path([(65,43),(86,43),(86,74),(111,74),(111,43),(167,43),
                (167,133),(65,133)],LIGHT,True)
        d.path([(65,113),(167,113)])
        d.path([(92,74),(92,64),(97,60),(102,64),(102,74)],METAL,True)
        feet(d,(97,),133,31)
    elif i in (4,5):
        male=i==5
        seam=95 if male else 83
        d.path([(79,35),(148,35),(148,seam),(151,seam+6),(151,139),(146,143),
                (80,143),(75,138),(75,seam+6),(79,seam)],LIGHT,True)
        d.path([(79,42),(148,42)])
        d.path([(79,seam),(148,seam)])
        d.rect(84,seam+9,6,124-(seam+9))
        d.path([(142,seam+8),(142,137)])
        feet(d,(111,),143,23,15)
    elif i==6:
        d.path([(92,54),(166,54),(171,59),(171,143),(92,143)],LIGHT,True)
        d.path([(92,54),(92,143),(78,143),(78,133),(51,133),(51,65),(57,59),
                (69,59),(77,67),(77,77),(66,73),(66,99),(92,99)],LIGHT,True)
        d.rect(144,72,13,55)
    else:
        d.path([(55,50),(76,50),(81,56),(81,115),(102,115),(102,56),(108,50),
                (169,50),(169,126),(157,126),(157,139),(55,139)],LIGHT,True)
        d.path([(55,79),(45,96),(55,96)],LIGHT,True)
        d.path([(86,115),(86,103),(91,98),(96,103),(96,115)],METAL,True)
        feet(d,(82,111),139,27,6)


def kls_pin(column, near_latch):
    return column*2 + (1 if near_latch else 2)


def anchor(d, pin, x, y, axis=None):
    direction = f'portConstraint={axis};' if axis else ''
    target = ('ellipse;fillColor=#ffffff;fillOpacity=0;strokeColor=none;pointerEvents=1;'
              f'points=[[0.5,0.5,0]];{direction}')
    d.cell(x-6,y-6,12,12,target,port=str(pin),tooltip=f'Pin {pin}')


def breakout(d, pins, row, x0=45, gap=23):
    for n,pin in enumerate(pins):
        x = x0+gap*n
        d.label(x-10,row-23,20,14,str(pin),10)
        d.circle(x,row,7,LIGHT)
        anchor(d,pin,x,row,'south')


def add_ports(d, i, view):
    if view==0:
        centers = (
            [('A',93,62),('B',139,62)],
            [('B',93,62),('A',139,62)],
            [('1',88,73),('2',116,73),('3',144,73)],
            [('3',88,73),('2',116,73),('1',144,73)],
            [('−',116,61),('+',116,123)],
            [('−',116,61),('+',116,123)],
        )
        if i<6:
            for pin,x,y in centers[i]:
                anchor(d,pin,x,y)
        else:
            for n in range(10):
                col = 9-n if i==7 else n
                for y,near in ((57,False),(80,True)):
                    anchor(d,kls_pin(col,near),45+23*n,y)
    elif view==1:
        # Unlike the top view, the female Connfly broad-face projection
        # shows inspection windows, so its wire ends are at the body edge.
        centers = (
            [('A',91,120),('B',141,120)],
            [('B',91,165),('A',141,165)],
            [('1',86,137),('2',116,137),('3',146,137)],
            [('3',84,164),('2',116,164),('1',148,164)],
            [('−',88,166),('+',144,166)],
            [('+',88,166),('−',144,166)],
        )
        if i<6:
            for pin,x,y in centers[i]:
                anchor(d,pin,x,y,None if i==0 else 'south')
        elif i==6:
            d.label(15,147,270,16,'Kablo çıkışı · kilide yakın sıra',10)
            breakout(d,range(19,0,-2),184)
            d.label(15,193,270,16,'Kablo çıkışı · uzak sıra',10)
            breakout(d,range(20,1,-2),230)
        else:
            for n in range(10):
                x=45+23*n
                pin=kls_pin(9-n,True)
                d.label(x-9,124,18,13,str(pin),10)
                anchor(d,pin,x,166,'south')
            d.label(15,181,270,16,'Arkada kalan sıra',10)
            breakout(d,range(20,1,-2),220)
    elif i>=6:
        d.label(15,158 if i==6 else 172,270,14,'Kilide yakın sıra',10)
        breakout(d,range(1,20,2),197 if i==6 else 210)
        d.label(15,207 if i==6 else 219,270,14,'Uzak sıra',10)
        breakout(d,range(2,21,2),246 if i==6 else 257)
    else:
        d.label(21,174,190,15,'Pin bağlantıları',10)
        breakout(d,(['A','B'] if i<2 else ['1','2','3'] if i<4 else ['+','−']),
                 209,x0=88 if i in (2,3) else 101,gap=28)


def sch(d,i):
    names = (['A','B'] if i<2 else ['1','2','3'] if i<4 else
             ['+','−'] if i<6 else [str(pin) for pin in range(1,21)])
    n = len(names) if i<6 else 10
    y0 = 36
    step = 20
    d.rect(46,y0,140,step*n,LIGHT)
    d.label(46,10,140,18,'J?',12,bold=True)
    for j, name in enumerate(names):
        row = j if i<6 else j//2
        y=y0+step*row+step/2
        east = i%2==0 if i<6 else j%2==1
        x = 186 if east else 26
        label_x = 148 if east else 49
        d.label(label_x,y-8,35,16,name,11,bold=True)
        # A separate vertex gives every contact its own wire endpoint.
        direction = 'east' if east else 'west'
        d.rect(x,y-1.5,20,3,INK,INK,
               f'portConstraint={direction};points=[[{1 if east else 0},0.5]];',
               port=name)
        if row:
            left, right = (151,185) if east else (47,80)
            d.path([(left,y-step/2),(right,y-step/2)])

def make(i, view):
    brand, part, description, pitch, source = parts[i]
    w = 298 if i>=6 and view in (0,1,2) else 232
    h = ((181 if 4<=i<6 else 141 if i>=6 else 132) if view==0 else
         (244 if i>=6 else 182) if view==1 else (270 if i>=6 else 222) if view==2 else
         (247 if i>=6 else 110))
    model,root = graph()
    title = f'{brand} {part} | {VIEWS[view]}'
    note = ('A/B, eşleşen konum kodları.' if i<2 else
            'J4 düzeni. Tekler kilide yakın sıra, çiftler uzak sıra. 1 işaretli uçta.' if i>=6 else
            'Artı düz uçta, eksi pahlı uçta.' if 4<=i<6 else
            'Pin 1 üçgenle işaretli.')
    obj = ET.SubElement(root,'object',id='part',label='',manufacturer=brand,partNumber=part,
                        view=VIEWS[view],description=description,pitch=pitch,
                        datasheet=source,note=note,tooltip=f'{part} — {VIEWS[view]}')
    group = ET.SubElement(obj,'mxCell',parent='1',vertex='1',connectable='0',
                          style='group;html=1;recursiveResize=0;')
    ET.SubElement(group,'mxGeometry',x='0',y='0',width=str(w),height=str(h),**{'as':'geometry'})
    drawing=Drawing(root,'part','detail')
    (face,front,side,sch)[view](drawing,i)
    if view<3:
        add_ports(drawing,i,view)
    return model, root, title, w, h


GRAY = '#6b6b6b'

# ---------- terminal / port yardımcıları ----------
def line(d, a, b):
    d.path([a, b])

def dline(d, x, y1, y2):
    d.cell(x-1, y1, 2, y2-y1, f'shape=line;direction=south;dashed=1;dashPattern=4 3;strokeColor={INK};fillColor=none;')

def drect(d, x, y, w, h):
    d.rect(x, y, w, h, 'none', extra='dashed=1;dashPattern=3 2;')

def tab(d, x, y, w=12, h=32, hole=True):
    r = w/2
    d.path([(x-r, y), (x+r, y), (x+r, y+h-4), (x+r-2, y+h), (x-r+2, y+h), (x-r, y+h-4)], METAL, True)
    if hole and w >= 9:
        d.rect(x-2, y+h-13, 4, 6, '#ffffff', extra='rounded=1;arcSize=50;')

def screw(d, x, y, w):
    d.circle(x, y, w, METAL)
    k = w*0.22
    line(d, (x-k, y+k), (x+k, y-k))
    line(d, (x-k, y-k), (x+k, y+k))

def earth(d, x, y):
    line(d, (x, y), (x, y+6))
    for i, half in enumerate((8, 5, 2)):
        line(d, (x-half, y+6+i*3), (x+half, y+6+i*3))

def fuse(d, x, y, w=36, h=12):
    d.rect(x, y-h/2, w, h)
    line(d, (x, y), (x+w, y))

def dot(d, x, y, r=3.5):
    d.circle(x, y, r*2, INK)

def stub(d, x, y, pin, east):
    sx = x if east else x-22
    d.rect(sx, y-1.5, 22, 3, INK, INK,
           f'portConstraint={"east" if east else "west"};points=[[{int(east)},0.5,0]];', port=pin)

DIRS = {'west': (-1, 0, '[[0,0.5,0]]'), 'east': (1, 0, '[[1,0.5,0]]'),
        'north': (0, -1, '[[0.5,0,0]]'), 'south': (0, 1, '[[0.5,1,0]]')}

def port(d, key, x, y, axis, size=10):
    """Visible wire end. Its single connection point sits on the outer edge, facing `axis`,
    so draw.io's orthogonal router leaves the part instead of crossing the drawing."""
    pts = DIRS[axis][2]
    d.cell(x-size/2, y-size/2, size, size,
           f'ellipse;fillColor=#ffffff;strokeColor={INK};pointerEvents=1;'
           f'portConstraint={axis};points={pts};', port=key, tooltip=f'Pin {key}')

def lead(d, key, a, b, axis, dashed=False, size=10):
    """Wire lead from terminal point a to the port centred at b."""
    dx, dy, _ = DIRS[axis]
    ex, ey = b[0]-dx*size/2, b[1]-dy*size/2
    pts = [a, (ex, ey)] if a[0] == ex or a[1] == ey else [a, (a[0], ey) if dx else (ex, a[1]), (ex, ey)]
    d.path(pts)
    if dashed:
        cell = d.root[-1]
        cell.set('style', cell.get('style')+'dashed=1;dashPattern=3 2;')
    port(d, key, b[0], b[1], axis, size)

def pinrow(d, items, y, label_above=True, size=10):
    """items: [(x, key)] — terminal ends aligned with the drawing, wires leave downwards."""
    for x, key in items:
        ly = y-19 if label_above else y+8
        d.label(x-18, ly, 36, 13, key, size)
        port(d, key, x, y, 'south')

