from pathlib import Path
import math, wave, struct, json
base=Path('public/assets'); manifest=[]
def save(f,s):
 p=base/f;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s);manifest.append(str(f))
def svg(w,h,s): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{s}</svg>'
suits={'s':('♠','#141923'),'h':('♥','#c42439'),'c':('♣','#126e49'),'d':('♦','#2468b5')}
paths={'s':'M0 -20C-8 -7 -22 1 -22 13C-22 26 -6 28 -2 17L-8 34H8L2 17C6 28 22 26 22 13C22 1 8 -7 0 -20Z','h':'M0 29C-9 19 -24 6 -24 -7C-24 -22 -8 -25 0 -13C8 -25 24 -22 24 -7C24 6 9 19 0 29Z','c':'M0 -23C13 -23 19 -9 10 -1C31 -7 35 19 17 23C9 24 4 19 2 15L9 34H-9L-2 15C-4 19 -9 24 -17 23C-35 19 -31 -7 -10 -1C-19 -9 -13 -23 0 -23Z','d':'M0 -25L23 4 0 33 -23 4Z'}
for theme in ['classic','four','solid','large','royal']:
 for suit,(symbol,ink) in suits.items():
  for rank in range(2,15):
   color=('#141923' if suit in 'sc' else '#c42439') if theme in ('classic','royal') else ink
   bg=color if theme=='solid' else '#f6f7f9';fg='#fff' if theme=='solid' else color;r={11:'J',12:'Q',13:'K',14:'A'}.get(rank,str(rank))
   if theme=='royal' and rank in (11,12,13):
    center=f'<g stroke="{fg}" stroke-width="2" fill="none"><path d="M26 103L38 80 65 66 92 80 104 103 96 146 65 164 34 146Z"/><path d="M39 80L35 56 49 68 65 48 81 68 95 56 91 80Z" fill="{fg}"/><path d="M48 109Q65 101 82 109M53 136Q65 144 77 136M65 112L60 128 70 128M39 145L91 91M39 91L91 145"/></g>'
   else: center=f'<path d="{paths[suit]}" transform="translate(83 116) scale({1.23 if theme=="large" else .91})" fill="{fg}"/>'
   save(f'cards/{theme}/{rank}{suit}.svg',svg(130,180,f'<rect x="1" y="1" width="128" height="178" rx="9" fill="{bg}" stroke="#a4a9b0" stroke-width="2"/><path d="M9 8H121" stroke="#ffffff" opacity=".5"/><text x="9" y="62" font-family="Arial,sans-serif" font-size="58" font-weight="900" letter-spacing="-4" fill="{fg}">{r}</text><path d="{paths[suit]}" transform="translate(25 86) scale(.44)" fill="{fg}"/>{center}<g transform="translate(130 180) rotate(180)"><text x="10" y="34" font-family="Arial,sans-serif" font-size="24" font-weight="bold" fill="{fg}">{r}</text><path d="{paths[suit]}" transform="translate(18 48) scale(.25)" fill="{fg}"/></g>'))
for i,col in enumerate(['#c92c46','#527fba','#25a887','#a97cda','#cba665','#8b9096','#ec6b35','#e6e7eb']):
 pattern=''.join(f'<path d="M{x} 0L{x+180} 180M{x} 0L{x-180} 180" stroke="{col}" opacity=".35"/>' for x in range(-180,311,16))
 save(f'backs/{i}.svg',svg(130,180,f'<rect width="130" height="180" rx="9" fill="#e2e5e8"/><rect x="5" y="5" width="120" height="170" rx="6" fill="#11151b" stroke="{col}" stroke-width="3"/><clipPath id="clip"><rect x="9" y="9" width="112" height="162" rx="4"/></clipPath><g clip-path="url(#clip)">{pattern}</g><path d="M65 33L110 90 65 147 20 90Z" fill="#101319" stroke="{col}" stroke-width="2"/><text x="65" y="107" text-anchor="middle" font-size="46" font-family="Arial" font-weight="900" font-style="italic" fill="#f5f6f7">2<tspan fill="{col}">7</tspan></text>'))
for i,col in enumerate(['#c52b43','#3686b4','#2f9f72','#292d36','#b79248','#7a5cb0','#dfe2e5','#d96929']):
 marks=''.join(f'<path d="M57 9H71L73 25H55Z" fill="#e8e9ea" transform="rotate({a} 64 48)"/>' for a in range(0,360,45))
 save(f'chips/{i}.svg',svg(128,96,f'<defs><linearGradient id="e" x2="0" y2="1"><stop stop-color="{col}"/><stop offset="1" stop-color="#11141a"/></linearGradient></defs><ellipse cx="64" cy="62" rx="59" ry="29" fill="#090b0d"/><path d="M5 47V62A59 29 0 0 0 123 62V47" fill="url(#e)" stroke="#15171d"/><ellipse cx="64" cy="47" rx="59" ry="39" fill="{col}" stroke="#d1d3d5" stroke-width="2"/><g transform="translate(0 13) scale(1 .72)">{marks}<circle cx="64" cy="48" r="31" fill="#151a21" stroke="#e8e9ea" stroke-width="2"/><text x="64" y="55" text-anchor="middle" font-size="23" font-family="Arial" font-weight="bold" fill="#fff">27</text></g>'))
# Original vector portrait series, not photographic assets.
for i in range(24):
 palette=['#a44751','#587c99','#4b8d7d','#b58a5b','#8061a0','#55738c'];col=palette[i%6];skin=['#d8a67d','#a9775a','#e1bc99','#8c5842'][i%4];hair=['#1a1b20','#503426','#252c37','#8b624a'][i//6];glasses='<path d="M24 49H43V59H26ZM53 49H72L70 59H53ZM43 52H53" fill="#131c28" stroke="#a7bdcf" stroke-width="2"/>' if i%3==0 else '<path d="M29 52H39M57 52H67" stroke="#292129" stroke-width="3"/>'
 save(f'avatars/{i}.svg',svg(96,96,f'<defs><radialGradient id="bg"><stop stop-color="{col}"/><stop offset="1" stop-color="#161b25"/></radialGradient><linearGradient id="coat"><stop stop-color="{col}"/><stop offset="1" stop-color="#171b24"/></linearGradient></defs><rect width="96" height="96" rx="48" fill="url(#bg)"/><path d="M4 96Q9 74 32 71L48 80 64 71Q87 74 92 96Z" fill="url(#coat)"/><path d="M38 65H58V80L48 88 38 80Z" fill="{skin}"/><path d="M23 35Q25 15 48 15Q71 15 73 35L70 61Q65 75 48 77Q31 75 26 61Z" fill="{skin}"/><path d="M23 44Q16 15 39 11Q68 1 77 27L72 49 65 29 54 25 40 32 30 29Z" fill="{hair}"/><path d="M27 44L42 42M54 42L69 44" stroke="{hair}" stroke-width="3" stroke-linecap="round"/>{glasses}<path d="M48 53L45 62 51 62M39 67Q48 72 57 67" fill="none" stroke="#583c36" stroke-width="2" stroke-linecap="round"/><path d="M33 75L48 88 63 75 69 96H27Z" fill="#121720"/></svg>'.replace('</svg>','')))
for i,col in enumerate(['#245c44','#252d3c','#204e73','#56313e','#584e2e','#3c3262']):
 save(f'tables/{i}.svg',svg(1200,700,f'<defs><radialGradient id="felt"><stop stop-color="{col}"/><stop offset="1" stop-color="#101c21"/></radialGradient><linearGradient id="rail" x2="0" y2="1"><stop stop-color="#656b71"/><stop offset=".18" stop-color="#21252a"/><stop offset=".8" stop-color="#101217"/><stop offset="1" stop-color="#555a62"/></linearGradient><pattern id="grain" width="5" height="5" patternUnits="userSpaceOnUse"><path d="M0 5L5 0" stroke="#fff" opacity=".027"/></pattern></defs><rect x="12" y="25" width="1176" height="650" rx="320" fill="#090b0e"/><rect x="9" y="9" width="1182" height="652" rx="320" fill="url(#rail)" stroke="#a0a1a4" stroke-width="2"/><rect x="59" y="54" width="1082" height="562" rx="275" fill="url(#felt)" stroke="#777e80" stroke-width="2"/><rect x="59" y="54" width="1082" height="562" rx="275" fill="url(#grain)"/><rect x="80" y="74" width="1040" height="522" rx="255" fill="none" stroke="#ffffff" opacity=".18"/><text x="600" y="440" text-anchor="middle" font-family="Arial" font-weight="900" font-style="italic" font-size="84" fill="#ffffff" opacity=".08">27 POKER</text>'))
for i,(f,hz) in enumerate([('deal',720),('chip',440),('turn',850),('warning',380),('win',600),('fold',220),('time',510)]):
 p=base/f'audio/{f}.wav';p.parent.mkdir(parents=True,exist_ok=True)
 with wave.open(str(p),'wb') as w:
  w.setparams((1,2,22050,0,'NONE','not compressed'));frames=[]
  for n in range(int(22050*(.35 if f=='win' else .13))):
   t=n/22050;v=math.sin(2*math.pi*hz*t)+.25*math.sin(2*math.pi*hz*2.03*t);frames.append(struct.pack('<h',int(4800*v*math.exp(-t*15)*min(1,t*200))))
  w.writeframes(b''.join(frames))
 manifest.append(f'audio/{f}.wav')
(base/'manifest.json').write_text(json.dumps({'generator':'original procedural vector assets; no external artwork','files':manifest},ensure_ascii=False,indent=2));print(len(manifest),'assets')
