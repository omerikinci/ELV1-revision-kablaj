"""İlk 4 konnektör ailesi (DEGSON, CONNFLY, AMASS XT60-F/M, KLS XL4 2x10) üreticisi.
Kütüphanenin ilk 32 girdisini (8 parça x 4 görünüş) ve katalogun ilk 5 sayfasını
(Üst/Ön/Yan görünüş, Bağlantı sembolü, Kaynaklar) üretir; diğer girdi ve sayfalara dokunmaz.
Kullanım: python3 araclar/eski_konnektorler.py [cikis_klasoru]   (varsayılan: repo kökü)
"""
import base64
import copy
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ortak import GRAY, lead, port, stub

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
    def __init__(self, root, parent, prefix, ox=0, oy=0):
        self.root, self.parent, self.prefix = root, parent, prefix
        self.ox, self.oy = ox, oy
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
        ET.SubElement(cell, 'mxGeometry', x=str(x + self.ox), y=str(y + self.oy), width=str(w), height=str(h), **{'as':'geometry'})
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
    elif i==3:
        d.path([(54,43),(78,43),(78,68),(154,68),(154,43),
                (178,43),(178,133),(54,133)],LIGHT,True)
        d.path([(54,107),(178,107)])
        for x in (68,164):
            d.rect(x-6,75,12,24)
        for x in (84,116,148):
            feet(d,(x,),133,31)
            d.path([(x-3,68),(x-3,58),(x,54),(x+3,58),(x+3,68)],METAL,True)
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


def fan_lead(d, key, ax, ay, bx, by, y_bend, axis, dashed=False):
    if ax == bx:
        lead(d, key, (ax, ay), (bx, by), axis, dashed=dashed)
        return
    d.path([(ax, ay), (ax, y_bend), (bx, y_bend)])
    if dashed:
        cell = d.root[-1]
        cell.set('style', cell.get('style') + 'dashed=1;dashPattern=3 2;')
    lead(d, key, (bx, y_bend), (bx, by), axis, dashed=dashed)


def fan_lead_h(d, key, ax, ay, bx, by, x_bend, axis, dashed=False):
    if ay == by:
        lead(d, key, (ax, ay), (bx, by), axis, dashed=dashed)
        return
    d.path([(ax, ay), (x_bend, ay), (x_bend, by)])
    if dashed:
        cell = d.root[-1]
        cell.set('style', cell.get('style') + 'dashed=1;dashPattern=3 2;')
    lead(d, key, (x_bend, by), (bx, by), axis, dashed=dashed)


def add_ports(d, i, view):
    if view == 0:
        if i < 2:
            male = i == 1
            contact_top = 50 if male else 48
            for x, pin in zip((93, 139), ('B', 'A') if male else ('A', 'B')):
                lead(d, pin, (x, contact_top), (x, -2), 'north')
        elif i < 4:
            male = i == 3
            contact_bot = 76.5 if male else 81.5
            for x, pin in zip((88, 116, 144), ('3', '2', '1') if male else ('1', '2', '3')):
                lead(d, pin, (x, contact_bot), (x, 116), 'south')
        elif i < 6:
            for y, pin in ((61, '−'), (123, '+')):
                lead(d, pin, (97.5, y), (54, y), 'west')
        else:
            male = i == 7
            r1_top = 54 if male else 51
            r2_bot = 83 if male else 86
            for n in range(10):
                x = 45 + 23 * n
                col = 9 - n if male else n
                p_top = str(kls_pin(col, False))
                p_bot = str(kls_pin(col, True))
                lead(d, p_top, (x, r1_top), (x, 5), 'north')
                d.label(x - 11, -19, 22, 15, p_top, 10)
                lead(d, p_bot, (x, r2_bot), (x, 138), 'south')
                d.label(x - 11, 146, 22, 15, p_bot, 10)
            d.marker(252 if male else 45, 167, down=False)
    elif view == 1:
        if i == 0:
            for x, pin in ((91, 'A'), (141, 'B')):
                lead(d, pin, (x, 135), (x, 178), 'south')
                d.label(x - 12, 186, 24, 14, pin, 10)
        elif i == 1:
            for x, pin in ((91, 'B'), (141, 'A')):
                lead(d, pin, (x, 165), (x, 178), 'south')
                d.label(x - 12, 186, 24, 14, pin, 10)
        elif i == 2:
            for x, pin in ((86, '1'), (116, '2'), (146, '3')):
                lead(d, pin, (x, 137), (x, 160), 'south')
                d.label(x - 10, 168, 20, 13, pin, 10)
            d.marker(86, 188, False)
        elif i == 3:
            for x, pin in ((84, '3'), (116, '2'), (148, '1')):
                lead(d, pin, (x, 164), (x, 178), 'south')
                d.label(x - 10, 186, 20, 13, pin, 10)
            d.marker(148, 206, False)
        elif i in (4, 5):
            pins = (('−', 88), ('+', 144)) if i == 4 else (('+', 88), ('−', 144))
            for pin, x in pins:
                lead(d, pin, (x, 166), (x, 180), 'south')
                d.label(x - 12, 188, 24, 15, pin, 12, bold=True)
        else:
            y_start = 143 if i == 6 else 166
            y_port = 206 if i == 6 else 229
            for n in range(10):
                ax = 45 + 23 * n
                for offset, k, pin, dashed in (
                    (-2, 2 * n, 20 - 2 * n, True),
                    (2, 2 * n + 1, 19 - 2 * n, False),
                ):
                    px = 21 + 22 * k - d.ox
                    level = k if k < 10 else 19 - k
                    y_bend = y_start + 6 + level * 5
                    fan_lead(d, str(pin), ax + offset, y_start, px, y_port, y_bend, 'south', dashed=dashed)
                    d.label(px - 10, y_port + 8, 20, 13, str(pin), 9, color=GRAY if dashed else INK)
            d.label(16 - d.ox, y_port + 25, 428, 14,
                    'Düz: kilide yakın sıra (tek) · kesikli: uzak sıra (çift)', 9, color=GRAY)
    elif i == 0:
        fan_lead_h(d, 'B', 185, 137, 208, 148, 194, 'east', dashed=True)
        fan_lead_h(d, 'A', 185, 131, 208, 120, 194, 'east', dashed=False)
        d.label(198, 100, 20, 14, 'A', 10, color=INK)
        d.label(198, 155, 20, 14, 'B', 10, color=GRAY)
        d.label(20, 174, 192, 14, 'Düz: ön (A) · kesikli: arka (B)', 9, color=GRAY)
    elif i == 1:
        fan_lead(d, 'B', 112, 165, 125, 190, 175, 'south', dashed=True)
        fan_lead(d, 'A', 108, 165, 95, 190, 175, 'south', dashed=False)
        d.label(85, 198, 20, 13, 'A', 10, color=INK)
        d.label(115, 198, 20, 13, 'B', 10, color=GRAY)
        d.label(20, 214, 192, 14, 'Düz: ön (A) · kesikli: arka (B)', 9, color=GRAY)
    elif i == 2:
        fan_lead(d, '2', 89, 137, 89, 168, 151, 'south', dashed=True)
        fan_lead(d, '3', 92, 137, 117, 168, 151, 'south', dashed=True)
        fan_lead(d, '1', 86, 137, 61, 168, 151, 'south', dashed=False)
        for x, pin, col in ((61, '1', INK), (89, '2', GRAY), (117, '3', GRAY)):
            d.label(x - 10, 176, 20, 13, pin, 10, color=col)
        d.label(20, 192, 192, 14, 'Düz: ön (1) · kesikli: arka (2, 3)', 9, color=GRAY)
    elif i == 3:
        fan_lead(d, '2', 97, 164, 97, 190, 175, 'south', dashed=True)
        fan_lead(d, '3', 99, 164, 125, 190, 175, 'south', dashed=True)
        fan_lead(d, '1', 95, 164, 69, 190, 175, 'south', dashed=False)
        for x, pin, col in ((69, '1', INK), (97, '2', GRAY), (125, '3', GRAY)):
            d.label(x - 10, 198, 20, 13, pin, 10, color=col)
        d.label(20, 214, 192, 14, 'Düz: ön (1) · kesikli: arka (2, 3)', 9, color=GRAY)
    elif i in (4, 5):
        fan_lead(d, '−', 114, 166, 126, 190, 176, 'south', dashed=True)
        fan_lead(d, '+', 108, 166, 96, 190, 176, 'south', dashed=False)
        d.label(86, 198, 20, 15, '+', 12, bold=True, color=INK)
        d.label(116, 198, 20, 15, '−', 12, bold=True, color=GRAY)
        d.label(20, 215, 192, 14, 'Düz: ön (+) · kesikli: arka (−)', 9, color=GRAY)
    else:
        y_start = 143 if i == 6 else 166
        y_port = 201 if i == 6 else 224
        x_near = 115 if i == 6 else 82
        x_far = 145 if i == 6 else 111
        # Left group: near-latch odd pins (1..19); draw dashed first, solid pin 1 last
        for j in range(9, -1, -1):
            pin = 1 + 2 * j
            px = 26 + 21 * j - d.ox
            y_bend = y_start + 6 + j * 5
            dashed = j > 0
            fan_lead(d, str(pin), x_near, y_start, px, y_port, y_bend, 'south', dashed=dashed)
            d.label(px - 10, y_port + 8, 20, 13, str(pin), 9, color=GRAY if dashed else INK)
        # Right group: far even pins (2..20); draw dashed first, solid pin 2 last
        x_right0 = 245 if i == 6 else 244
        for j in range(9, -1, -1):
            pin = 2 + 2 * j
            px = x_right0 + 21 * j - d.ox
            y_bend = y_start + 6 + (9 - j) * 5
            dashed = j > 0
            fan_lead(d, str(pin), x_far, y_start, px, y_port, y_bend, 'south', dashed=dashed)
            d.label(px - 10, y_port + 8, 20, 13, str(pin), 9, color=GRAY if dashed else INK)
        d.label(16 - d.ox, y_port + 25, 210, 14, 'Kilide yakın sıra (düz: 1 · kesikli: 3–19)', 9, color=GRAY)
        d.label(234 - d.ox, y_port + 25, 210, 14, 'Uzak sıra (düz: 2 · kesikli: 4–20)', 9, color=GRAY)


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
        label_x = 148 if east else 49
        d.label(label_x,y-8,35,16,name,11,bold=True)
        # A separate vertex gives every contact its own wire endpoint.
        stub(d, 186 if east else 46, y, name, east)
        if row:
            left, right = (151,185) if east else (47,80)
            d.path([(left,y-step/2),(right,y-step/2)])

def shape_box(i, view):
    if view == 0:
        if i < 2:
            return 232, 138, 0, 16
        if i < 4:
            return 232, 132, 0, 0
        if i < 6:
            return 232, 181, 0, 0
        return 298, 194, 0, 22
    if view == 1:
        if i < 2:
            return 232, 204, 0, 0
        if i == 2:
            return 232, 196, 0, 0
        if i == 3:
            return 232, 212, 0, 0
        if i < 6:
            return 232, 208, 0, 0
        if i == 6:
            return 460, 216, 82, -34
        return 460, 244, 82, -30
    if view == 2:
        if i == 0:
            return 232, 194, 0, 0
        if i == 1:
            return 232, 232, 0, 0
        if i == 2:
            return 232, 210, 0, 0
        if i < 6:
            return 232, 232, 0, 0
        if i == 6:
            return 460, 212, 100, -34
        return 460, 238, 133, -30
    return 232, (247 if i >= 6 else 110), 0, 0

def make(i, view):
    brand, part, description, pitch, source = parts[i]
    w, h, ox, oy = shape_box(i, view)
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
    drawing=Drawing(root,'part','detail',ox,oy)
    (face,front,side,sch)[view](drawing,i)
    if view<3:
        add_ports(drawing,i,view)
    return model, root, title, w, h

entries=[]
catalog=ET.Element('mxfile',host='Electron',version='32.7.4')
for view,name in enumerate(VIEWS):
    model, root=graph()
    diagram=ET.SubElement(catalog,'diagram',id=f'view{view}',name=name)
    diagram.append(model)
    d=Drawing(root,'1','caption')
    d.label(56,29,1008,38,'ELV1 Revision · Konnektörler',27,'left',True)
    subtitle = ('Parçaya doğrudan eşleşme yüzünden bakılır. Sol ve sağ çizimler karşılıklı bakışlardır.' if view==0 else
                'Geniş gövde yüzü. DEGSON vidalı fişte kablo girişleri gösterilir.' if view==1 else
                'Dar gövde profili. Üst üste düşen pinler ayrı bağlantı noktalarıyla gösterilir.' if view==2 else
                'Her siyah terminale ayrı kablo bağlanabilir. J? alanını konnektör referansıyla değiştir.')
    d.label(56,72,1008,24,f'{name}  /  {subtitle}',13,'left',False,'#434343')
    d.rect(56,106,1008,1,INK)
    made = [make(i, view) for i in range(len(parts))]
    for lm, lr, title, w, h in made:
        entries.append({'title':title,'w':w,'h':h,'aspect':'fixed','xml':ET.tostring(lm,encoding='unicode')})
    y = 120
    for row in range(4):
        row_h = max(made[2*row][4], made[2*row+1][4])
        text_y = y + 3 + row_h + 8
        for col in range(2):
            i = 2*row + col
            brand, part, desc, pitch, source = parts[i]
            lm, lr, title, w, h = made[i]
            cell_x = 56 + col*522
            for node in list(lr)[2:]:
                node = copy.deepcopy(node)
                if 'id' in node.attrib:
                    node.set('id', f'i{i}-' + node.get('id'))
                cell = node if node.tag=='mxCell' else node.find('mxCell')
                if cell.get('parent')=='1':
                    geo = cell.find('mxGeometry')
                    geo.set('x', str(cell_x + ((504 - w)//2)))
                    geo.set('y', str(y + 3 + ((row_h - h)//2)))
                else:
                    cell.set('parent', f'i{i}-' + cell.get('parent'))
                root.append(node)
            d.label(cell_x, text_y, 504, 20, f'{brand}  {part}', 13, bold=True)
            d.label(cell_x, text_y+21, 504, 16, f'{desc}  ·  {pitch}', 11)
        y = text_y + 37 + 22
    footer = y + 4
    model.set('pageHeight', str(footer + 44))
    d.rect(56,footer,1008,1,INK)
    d.label(56,footer+8,1008,20,'KLS pin sırası J4 şemasına göre verildi. DEGSON A/B, eşleşme konum kodlarıdır.',
            12,'left')

model,root=graph()
diagram=ET.SubElement(catalog,'diagram',id='sources',name='Kaynaklar')
diagram.append(model)
d=Drawing(root,'1','source')
d.label(56,29,1008,38,'Çizim kaynakları ve görünüş yönleri',26,'left',True)
notes=[
 ('DEGSON','2EDGK ve 2EDGVC, 02P, 5,08 mm. 2EDGK için 00A(H) D0, 2EDGVC için E06 üretici çizimi kullanıldı. A/B aynı eşleşme konumlarını gösterir. Çizimlerde mutlak pin numarası tanımlanmadığından A/B’yi kartın 1/2 numaralarına montaj öncesi eşleştir.', [('2EDGK üretici çizimi',deg_f),('2EDGVC üretici çizimi',deg_m),('2EDGK tam ürün kodu','https://www.ozdisan.com/en/p/pluggable-terminal-blocks-411/degson-2edgk-5-08-02p-13-00ah-597376'),('2EDGVC tam ürün kodu','https://www.ozdisan.com/en/p/pluggable-terminal-blocks-411/degson-2edgvc-5-08-02p-13-00ah-597375')]),
 ('CONNFLY','DS1066 çizimi, 1. sayfa dik erkek başlık, 2. sayfa dişi gövde. Üçgen 1. kontağı gösterir. I-DS1066-SCW003 krimp temas elemanları ayrı takılan gövdedir.', [('DS1066 üretici çizimi',conn),('SCW003 ürün kaydı','https://www.tme.eu/en/details/i-ds1066-scw03/raster-signal-connectors-2-00mm/connfly/i-ds1066-scw003/'),('3MVW6X ürün kaydı','https://www.ozdisan.com/en/p/pcb-connectors-310/connfly-ds1066-3mvw6x-493781')]),
 ('AMASS','XT60 V1.2 belgede F s.1 ve M s.2. Çizimler pah yukarı bakacak şekilde yerleştirildi. Pahlı uç −, düz uç +. XT60H-M örnek PDF’deki parçadır. Buradaki çizimler XT60-M ve XT60-F içindir.', [('XT60-F / XT60-M V1.2',xt),('Aynı üretici PDF’sinin alternatif kopyası','https://store.comet.bg/download-file.php?id=30568'),('AMASS XT60-M','https://www.china-amass.net/xt60-m-product/')]),
 ('KLS ELECTRONIC','XL4 çizimi, 1. sayfa H gövde, 2. sayfa krimp terminal, 3. sayfa S başlık. Üst görünüşte kilit altta. J4 şemasındaki 1–20 dizilimi kullanılır. Tek sayılar kilide yakın, çift sayılar uzak sıradadır. Pin 1 üçgenin olduğu uçtadır. Karşılıklı eşleşme yüzleri aynalanır. J4 KiCad footprint’i JST PUD. KLS parçasının mekanik uyumu ayrıca doğrulanmalıdır.', [('XL4 üretici çizimi',kls),('KLS seri bilgisi','https://www.klsconnector.com/2-00mm-pitch-jst-phsd-double-with-lock-type-wire-to-board-connector/'),('KLS 2X10-H ürün kaydı','https://www.ozdisan.com/en/p/housing-connectors-307/kls-electronic-l-kls1-xl4-2-00-2x10-h-628025'),('KLS 2X10-S ürün kaydı','https://www.ozdisan.com/p/pcb-konnektorler-310/kls-electronic-l-kls1-xl4-2-00-2x10-s-628027')]),
]
for j,(name,body,links) in enumerate(notes):
    y=101+j*164
    d.rect(56,y,1008,1,INK)
    d.label(56,y+11,1008,23,name,15,'left',True)
    d.label(56,y+39,1008,55,body,13,'left')
    for l,(title,url) in enumerate(links):
        d.label(56+l*252,y+102,245,26,title,12,'left',True,'#235691',url)
d.label(56,781,1008,38,'Üst görünüş eşleşme yüzüne bakar. Ön ve yan görünüşler üretici çizimlerinden alınan ölçek dışı gövde profilleridir.',12,'left')
# --- repo dosyalarına birleştir: ilk 32 girdi ve ilk 5 sayfa bu betikten, gerisi aynen kalır ---
import sys
ROOT = Path(__file__).resolve().parent.parent
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
old_cat = ET.parse(ROOT/'ELV1-revision-konnektorler.drawio').getroot()
old_lib = ET.parse(ROOT/'ELV1-revision-konnektor-kutuphanesi.xml').getroot()
assert len(entries) == 32 and len(catalog) == 5
for page in list(old_cat)[:5]:
    old_cat.remove(page)
for k, page in enumerate(list(catalog)):
    old_cat.insert(k, page)
old_entries = json.loads(old_lib.text)
old_lib.text = json.dumps(entries + old_entries[32:], ensure_ascii=False, indent=2)
out.mkdir(parents=True, exist_ok=True)
ET.indent(old_cat, space='  ')
ET.ElementTree(old_cat).write(out/'ELV1-revision-konnektorler.drawio', encoding='utf-8', xml_declaration=True)
ET.ElementTree(old_lib).write(out/'ELV1-revision-konnektor-kutuphanesi.xml', encoding='utf-8')
print('eski konnektörler: 32 girdi, 5 sayfa ->', out)
