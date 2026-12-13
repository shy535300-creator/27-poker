"""Original vector assets. Families deliberately share a visual grammar; not AAA artwork."""
from pathlib import Path
from math import sin,cos,pi
import json
p=Path('public/assets')
def save(name,body,w,h):
 f=p/name; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{body}</svg>')
def suit(s,x,y,z,color):
 paths={'s':'M0-20C-9-7-23 1-23 13C-23 28-8 29-3 17L-9 33H9L3 17C8 29 23 28 23 13C23 1 9-7 0-20Z','h':'M0 28C-12 15-25 4-25-8C-25-23-8-27 0-14C8-27 25-23 25-8C25 4 12 15 0 28Z','c':'M0-22C14-22 18-8 10 1C31-7 35 19 17 23C9 24 4 19 2 15L9 34H-9L-2 15C-4 19-9 24-17 23C-35 19-31-7-10 1C-18-8-14-22 0-22Z','d':'M0-27L24 3 0 33-24 3Z'}
 return f'<path d="{paths[s]}" transform="translate({x} {y}) scale({z})" fill="{color}"/>'
def text(s,x,y,size,color,weight=800,anchor='start'):
 return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Arial,Helvetica,sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}">{s}</text>'
colors={'s':'#171b22','h':'#b52139','c':'#117154','d':'#185ab2'}
for theme in ['ivory','edge','midnight','titanium','pip']:
 for s,ink in colors.items():
  for rank in range(2,15):
   r={11:'J',12:'Q',13:'K',14:'A'}.get(rank,str(rank));bg={'ivory':'#fff6df','edge':'#f7f8fa','midnight':'#111820','titanium':'#e9edf0','pip':'#fffefd'}[theme];fg=('#f4f6fa' if s=='s' else {'h':'#ff7184','c':'#67deb1','d':'#7eb9ff'}[s]) if theme=='midnight' else ink
   base=f'<rect x="1.5" y="1.5" width="127" height="177" rx="10" fill="{bg}" stroke="#949aa0" stroke-width="2"/>'
   if theme=='ivory':
    base+=f'<rect x="7" y="7" width="116" height="166" rx="6" fill="none" stroke="#bb9c64" stroke-width="1"/>'+text(r,14,49,39,fg)+suit(s,27,66,.35,fg)+suit(s,67,99,1.0,fg)+f'<path d="M43 153H87M50 157H80" stroke="#bb9c64"/>'
   elif theme=='edge':
    base+=f'<path d="M1 13Q1 1 13 1H117Q129 1 129 13V21H1Z" fill="{fg}"/>'+text(r,9,82,64,fg)+suit(s,90,112,1.04,fg)+suit(s,25,105,.49,fg)
   elif theme=='midnight':
    base+=f'<path d="M8 42V8H42M88 172H122V138" fill="none" stroke="{fg}" stroke-width="2"/>'+text(r,12,57,48,fg)+suit(s,65,113,1.2,fg)+f'<circle cx="65" cy="116" r="39" stroke="{fg}" opacity=".28" fill="none"/>'
   elif theme=='titanium':
    base+=f'<path d="M4 128L126 6V65L4 179Z" fill="{fg}" opacity=".075"/>'+text(r,65,82,63,fg,900,'middle')+suit(s,65,122,1.02,fg)
   else:
    base+=text(r,8,32,25,fg)+suit(s,17,47,.23,fg)
    if rank<=10:
     if rank==2: coords=[(65,51),(65,129)]
     elif rank==3: coords=[(65,49),(65,90),(65,131)]
     else:
      rows=2 if rank in (4,5) else 3 if rank in (6,7,8) else 4
      coords=[(x,48+84*j/(rows-1)) for j in range(rows) for x in (43,87)]
      extra=rank-len(coords)
      if extra==1: coords.append((65,90))
      if extra==2: coords.extend([(65,69),(65,111)])
     base+=''.join(suit(s,x,y,.30,fg) for x,y in coords)
    elif rank==14: base+=suit(s,65,90,1.4,fg)
    else:
     # mirrored geometric court figure, original artwork
     half=f'<g stroke="{fg}" stroke-width="1.6" stroke-linejoin="round"><path d="M31 88L38 59 65 46 92 59 99 88Z" fill="#ddc594"/><path d="M48 40L50 23 57 30 65 19 73 30 80 23 82 40Z" fill="{fg}"/><path d="M52 42H78V57L65 67 52 57Z" fill="#e7b99b"/><path d="M57 48H61M69 48H73M61 57H69" fill="none"/><path d="M44 61L86 88M86 61L44 88" stroke="{fg}"/><path d="M65 67L56 80 65 90 74 80Z" fill="{fg}"/></g>'
     base+=half+f'<g transform="translate(130 180) rotate(180)">{half}</g>'
   base+=f'<g transform="translate(130 180) rotate(180)">{text(r,8,29,22,fg)}{suit(s,16,42,.22,fg)}</g>'
   save(f'cards/{theme}/{rank}{s}.svg',base,130,180)
# 7 original back pattern families x 6 palettes = 42 alternatives, in addition to 8 existing backs.
palettes=[('#111820','#c64d61'),('#11251e','#5ac7a2'),('#131c36','#7ca8f5'),('#292016','#d4aa6d'),('#21142f','#bd90ed'),('#20252b','#c5ccd3')]
for motif in range(7):
 for palette,(bg,fg) in enumerate(palettes):
  i=8+motif*6+palette;body=f'<rect width="130" height="180" rx="10" fill="#e9e6df"/><rect x="5" y="5" width="120" height="170" rx="6" fill="{bg}" stroke="{fg}" stroke-width="2"/><clipPath id="c"><rect x="11" y="11" width="108" height="158" rx="4"/></clipPath><g clip-path="url(#c)" fill="none" stroke="{fg}">'
  if motif==0: body+=''.join(f'<circle cx="65" cy="90" r="{r}" opacity=".40"/>' for r in range(8,111,9))
  elif motif==1: body+=''.join(f'<path d="M{x} 0L{x+180} 180M{x} 0L{x-180} 180" opacity=".35"/>' for x in range(-180,310,22))
  elif motif==2: body+=''.join(f'<path d="M{x} 0V180" stroke-width="{2 if x%3 else 5}" opacity=".25"/>' for x in range(8,125,7))
  elif motif==3: body+=''.join(f'<path d="M65 90L{65+110*cos(a*pi/180):.2f} {90+110*sin(a*pi/180):.2f}" opacity=".4"/>' for a in range(0,360,10))
  elif motif==4: body+=''.join(f'<path d="M{x} {y-10}l9 10-9 10-9-10Z" opacity=".36"/>' for x in range(10,130,19) for y in range(0,185,21))
  elif motif==5: body+=''.join(f'<path d="M0 {y}Q32 {y-26}65 {y}T130 {y}" opacity=".4"/>' for y in range(-20,211,14))
  else: body+=''.join(f'<rect x="{x}" y="{y}" width="12" height="12" rx="2" opacity=".35" transform="rotate(45 {x+6} {y+6})"/>' for x in range(0,135,20) for y in range(0,185,20))
  body+=f'</g><rect x="34" y="54" width="62" height="72" rx="13" fill="{bg}" stroke="{fg}" stroke-width="1.5"/>'+text('27',65,101,36,fg,900,'middle')+text('POKER',65,114,9,fg,700,'middle')+f'<path d="M15 26V15H26M104 15H115V26M15 154V165H26M104 165H115V154" stroke="{fg}" fill="none" stroke-width="2"/>'
  save(f'backs/{i}.svg',body,130,180)
# 14 felt colour/pattern variants, each a selectable appearance, not unique 3D scenes.
for j,(fg,bg) in enumerate([('#639b87','#113b35'),('#7394b6','#203454'),('#c06473','#45252f'),('#c18e58','#4d3d21'),('#b59bd1','#392a51'),('#8a9ba5','#2d343b'),('#537a68','#152a22'),('#ba794d','#4b271f'),('#5fb7c5','#153f4e'),('#a4b0be','#313b4d'),('#86ad59','#294222'),('#d5c1a3','#554632'),('#ac777f','#402e36'),('#e15364','#262326')]):
 i=j+6
 grain=f'<pattern id="g" width="{9+j%3*4}" height="{9+j%3*4}" patternUnits="userSpaceOnUse"><path d="M0 0L12 12M0 12L12 0" stroke="white" opacity=".035"/></pattern>'
 body=f'<defs><radialGradient id="f"><stop stop-color="{fg}"/><stop offset="1" stop-color="{bg}"/></radialGradient><linearGradient id="r" x2="0" y2="1"><stop stop-color="#a3a6ac"/><stop offset=".13" stop-color="#282e35"/><stop offset=".82" stop-color="#101318"/><stop offset="1" stop-color="#5d6168"/></linearGradient>{grain}</defs><rect x="12" y="22" width="1176" height="657" rx="315" fill="#080a0c"/><rect x="8" y="8" width="1184" height="652" rx="315" fill="url(#r)" stroke="{fg}" stroke-width="2"/><rect x="57" y="53" width="1086" height="562" rx="275" fill="url(#f)" stroke="{fg}" stroke-width="2"/><rect x="57" y="53" width="1086" height="562" rx="275" fill="url(#g)"/><rect x="79" y="75" width="1042" height="518" rx="252" fill="none" stroke="white" opacity=".18"/><g opacity=".12">{text("27 POKER",600,440,84,"#fff",900,"middle")}</g>'
 save(f'tables/{i}.svg',body,1200,700)
manifest=json.loads((p/'manifest.json').read_text());manifest['generator']='Original procedural vector artwork and audio, base and expanded styles; not photographic or AAA artwork';manifest['files']=sorted(set(manifest['files'])|{str(f.relative_to(p)) for f in p.rglob('*.svg') if f.name!='pwa.svg'});(p/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
print('Asset manifest entries:',len(manifest['files']))
