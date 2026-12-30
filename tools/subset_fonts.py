#!/usr/bin/env python3
"""Rebuilds skill/grifo/assets/pdf-fonts.json, the fonts used in exported PDFs.

Run it in a folder with Figtree.ttf, Figtree-Italic.ttf, JetBrainsMono.ttf and NotoEmoji.ttf
(variable versions from the google/fonts repository) and DejaVuSans.ttf. Needs: pip install fonttools
Only needed to change which characters are available in the PDF.
"""
from pathlib import Path
SAIDA = Path(__file__).resolve().parent.parent / "skill/grifo/assets/pdf-fonts.json"

import base64,gzip,io,json
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont as inst
from fontTools import subset
def rng(*r): 
    o=set()
    for a,b in r:o|=set(range(a,b+1))
    return o
LAT=rng((0x20,0x7e),(0xa0,0x17f),(0x1e00,0x1eff),(0x2010,0x2027),(0x2030,0x203a),(0x20ac,0x20ac),(0x2122,0x2122),(0x2212,0x2212),(0x218,0x21b),(0x2c6,0x2dd))
BOX=rng((0x2190,0x21ff),(0x2500,0x25ff),(0x2200,0x22ff),(0x2713,0x2718))
SYM=rng((0x370,0x52f),(0x2070,0x209f),(0x2100,0x23ff),(0x2460,0x24ff),(0x2500,0x27bf),(0x2900,0x297f),(0x2b00,0x2bff))
EMO=rng((0x231a,0x231b),(0x23e9,0x23f3),(0x2600,0x27bf),(0x2b1b,0x2b1c),(0x2b50,0x2b55),(0x1f300,0x1f320),(0x1f32e,0x1f37f),(0x1f380,0x1f393),(0x1f3a4,0x1f3c6),(0x1f3d7,0x1f3e6),(0x1f3f3,0x1f3f7),(0x1f400,0x1f43c),(0x1f440,0x1f53d),(0x1f550,0x1f55b),(0x1f5a5,0x1f5ff),(0x1f600,0x1f64f),(0x1f680,0x1f6a5),(0x1f6a7,0x1f6ad),(0x1f6e0,0x1f6e9),(0x1f7e0,0x1f7eb),(0x1f90c,0x1f93a),(0x1f947,0x1f947),(0x1f9d0,0x1f9ff),(0x1fa99,0x1fa9b),(0x1fae0,0x1fae8))
files={};cov={}
def mk(name,src,uni,w=None):
    f=TTFont(src)
    if w: f=inst(f,{'wght':w})
    o=subset.Options();o.layout_features=['kern'] if name.startswith('Fig') else [];o.hinting=False;o.notdef_outline=True;o.name_IDs=[1,2,4,6];o.drop_tables+=['DSIG','GDEF'] if not name.startswith('Fig') else ['DSIG']
    s=subset.Subsetter(o);s.populate(unicodes=uni);s.subset(f)
    # a name of its own per weight, so the PDF does not mix up the fonts
    for r in f['name'].names:
        if r.nameID in(4,6): r.string=name
        if r.nameID==1: r.string=name
    b=io.BytesIO();f.save(b);files[name+'.ttf']=b.getvalue();return sorted(f.getBestCmap())
def pack(c):
    o=[]
    for x in c:
        if o and o[-1][1]==x-1:o[-1][1]=x
        else:o.append([x,x])
    return o
cov['Fig']=pack(mk('FigR','Figtree.ttf',LAT,400));mk('FigB','Figtree.ttf',LAT,700);mk('FigX','Figtree.ttf',LAT,800);mk('FigI','Figtree-Italic.ttf',LAT,400);mk('FigJ','Figtree-Italic.ttf',LAT,700)
cov['Mono']=pack(mk('Mono','JetBrainsMono.ttf',LAT|BOX,400))
cov['Sym']=pack(mk('Sym','DejaVuSans.ttf',SYM))
cov['Emo']=pack(mk('Emo','NotoEmoji.ttf',EMO,500))
for k,v in files.items():print(k,len(v),len(gzip.compress(v,9)))
d={'cov':cov,'gz':{k:base64.b64encode(gzip.compress(v,9,mtime=0)).decode() for k,v in files.items()}}
json.dump(d,open(SAIDA,'w'),separators=(',',':'))
