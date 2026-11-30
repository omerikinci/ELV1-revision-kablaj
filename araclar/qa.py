"""draw.io masaüstü uygulamasında gerçek fare sürüklemesiyle terminal testi.

1) draw.io'yu CDP ile aç (repo kökünden):
   '/Applications/draw.io.app/Contents/MacOS/draw.io' --disable-update \
     --user-data-dir=<scratch>/gui --remote-debugging-port=19227 ELV1-revision-konnektorler.drawio &
   (port hazır olana kadar bekle: curl -s http://127.0.0.1:19227/json/list | grep webSocket)
2) python3 araclar/qa.py <kutuphane.xml> <ilk_girdi_indeksi> [son_girdi_indeksi_dahil_degil]
   (websocket-client gerekir: python3 -m venv <scratch>/venv && <scratch>/venv/bin/pip install websocket-client)

Her girdi için: tek grup şekli, her terminal native port, fareyle isabet ediyor, tek bağlantı noktası
port sınırında ve portConstraint yönünde; sonra HER terminalden sürükleyip bir hedefe kablo bağlanıyor mu bakar.
"""
import sys, json, time
from pathlib import Path
import xml.etree.ElementTree as E
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cdp import js, rpc

lib = Path(sys.argv[1]); start = int(sys.argv[2])
entries = json.loads(E.parse(lib).getroot().text)
end = int(sys.argv[3]) if len(sys.argv) > 3 else len(entries)
print(js(r"""(() => {
 document.querySelector('#tester')?.remove(); const shell=document.createElement('div'); shell.id='tester';
 shell.style.cssText='position:fixed;inset:0;background:white;z-index:99999;overflow:hidden';
 document.body.appendChild(shell);
 window.testGraph=new Graph(shell); testGraph.setConnectable(true);
 testGraph.connectionHandler.setEnabled(true); testGraph.allowDanglingEdges=true;
 window.readShapes=(xml)=>EditorUi.prototype.stringToCells.call({editor:new Editor(null,testGraph)},xml);
 return {width:shell.clientWidth,height:shell.clientHeight};})()"""))

static = r"""((xml)=>{
 const g=testGraph,m=g.getModel(); m.clear();
 const blocks=readShapes(xml); if(blocks.length!==1) throw Error('grup sayısı '+blocks.length);
 const block=g.addCell(blocks[0]); g.moveCells([block],80,60);
 const ports=m.getChildren(block).filter(c=>c.value?.hasAttribute?.('terminal'));
 const names=[];
 for(const p of ports){
  const name=p.value.getAttribute('terminal'); names.push(name);
  const s=g.view.getState(p);
  if(!s||!g.isCellConnectable(p)||!s.shape) throw Error('native port değil: '+name);
  const hit=document.elementFromPoint(s.getCenterX(),s.getCenterY());
  if(!s.shape.node.contains(hit)) throw Error('fare isabet etmiyor: '+name+' -> '+hit?.outerHTML.slice(0,120));
  const cs=g.getAllConnectionConstraints(s,true);
  if(cs?.length!==1) throw Error('bağlantı noktası sayısı !=1: '+name);
  const dir=(s.style.portConstraint||'');
  const pt=cs[0].point, want={west:[0,null],east:[1,null],north:[null,0],south:[null,1]}[dir];
  if(!want) throw Error('portConstraint yok: '+name);
  if((want[0]!==null&&pt.x!==want[0])||(want[1]!==null&&pt.y!==want[1])) throw Error('bağlantı noktası '+dir+' kenarında değil: '+name);
 }
 if(new Set(names).size!==names.length) throw Error('tekrarlanan terminal adı: '+names);
 return names;})(XML)"""

drag = r"""((xml,pin)=>{
 const g=testGraph,m=g.getModel(); m.clear();
 const block=g.addCell(readShapes(xml)[0]); g.moveCells([block],80,60);
 const port=m.getChildren(block).find(c=>c.value?.getAttribute?.('terminal')===pin);
 const s=g.view.getState(port); window.testPort=port;
 const b=g.getGraphBounds();
 window.testTarget=g.insertVertex(g.getDefaultParent(),null,'',b.x+b.width+60,b.y+b.height/2,30,30,'shape=rectangle;');
 const pt=MODE?g.getConnectionPoint(s,g.getAllConnectionConstraints(s,true)[0]):{x:s.getCenterX(),y:s.getCenterY()};
 const t=g.view.getState(testTarget);
 return [Math.round(pt.x),Math.round(pt.y),Math.round(t.getCenterX()),Math.round(t.getCenterY())];})(XML,PIN)"""

def mouse(kind, x, y, buttons, button='none'):
    rpc('Input.dispatchMouseEvent', type=kind, x=x, y=y, button=button, buttons=buttons,
        clickCount=int(kind != 'mouseMoved'))

total = fails = 0
for i in range(start, end):
    e = entries[i]; X = json.dumps(e['xml'])
    try:
        names = js(static.replace('XML', X))
    except RuntimeError as err:
        fails += 1; print('HATA', i, e['title'], str(err)[:400]); continue
    for pin in names:
        # önce portun ortasından, olmazsa bağlantı noktasından (ince sembol uçları) sürükle
        # draw.io meşgulken (ör. aynı anda dışa aktarma) tek tük kaçırma olabiliyor: her yolu iki kez dene
        for mode in ('false', 'true', 'false', 'true'):
            x, y, tx, ty = js(drag.replace('XML', X).replace('PIN', json.dumps(pin)).replace('MODE', mode))
            mouse('mouseMoved', x-9, y-9, 0); mouse('mouseMoved', x+1, y+1, 0); mouse('mouseMoved', x, y, 0)
            time.sleep(.1); mouse('mouseMoved', x-1, y, 0)
            mouse('mousePressed', x, y, 1, 'left'); mouse('mouseMoved', x, y+22, 1)
            mouse('mouseMoved', tx-1, ty, 1); mouse('mouseMoved', tx, ty, 1); mouse('mouseReleased', tx, ty, 0, 'left')
            ok = js("Object.values(testGraph.model.cells).some(e=>e.edge&&e.source===testPort&&e.target===testTarget)")
            if ok: break
        total += 1
        if not ok:
            fails += 1; print('SÜRÜKLEME BAŞARISIZ', i, e['title'], pin, (x, y))
    print('ok' if names else 'TERMİNAL YOK', i, e['title'], len(names), 'terminal')
print(f'toplam sürükleme {total}, hata {fails}')
sys.exit(1 if fails else 0)
