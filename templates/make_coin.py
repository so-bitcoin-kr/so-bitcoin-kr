import math
W=720; C=W/2
def P(r,a): return C+r*math.cos(a), C+r*math.sin(a)
out=[]
out.append(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{W}" viewBox="0 0 {W} {W}">
<defs>
 <linearGradient id="rimG" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#FFF1B5"/><stop offset=".18" stop-color="#F2C24A"/><stop offset=".45" stop-color="#B9790F"/>
  <stop offset=".62" stop-color="#E9B23A"/><stop offset=".85" stop-color="#7A4A02"/><stop offset="1" stop-color="#4A2C00"/></linearGradient>
 <radialGradient id="faceG" cx=".36" cy=".3" r=".85">
  <stop offset="0" stop-color="#E9BE5C"/><stop offset=".3" stop-color="#B57A16"/><stop offset=".6" stop-color="#7A4A04"/>
  <stop offset=".85" stop-color="#4E2D00"/><stop offset="1" stop-color="#341E00"/></radialGradient>
 <radialGradient id="bandG" cx=".35" cy=".28" r=".9">
  <stop offset="0" stop-color="#FFF0B0"/><stop offset=".3" stop-color="#E8B240"/><stop offset=".65" stop-color="#A86C0A"/><stop offset="1" stop-color="#5A3600"/></radialGradient>
 <linearGradient id="symG" x1="0" y1="0" x2=".8" y2="1">
  <stop offset="0" stop-color="#FFF8D8"/><stop offset=".3" stop-color="#FBD873"/><stop offset=".55" stop-color="#E0A22A"/>
  <stop offset=".8" stop-color="#9C6205"/><stop offset="1" stop-color="#5E3A00"/></linearGradient>
 <filter id="bevel" x="-10%" y="-10%" width="120%" height="120%">
  <feGaussianBlur in="SourceAlpha" stdDeviation="5" result="b"/>
  <feSpecularLighting in="b" surfaceScale="9" specularConstant="1.35" specularExponent="24" lighting-color="#FFF3CC" result="s">
   <fePointLight x="120" y="40" z="380"/></feSpecularLighting>
  <feComposite in="s" in2="SourceAlpha" operator="in" result="si"/>
  <feOffset in="SourceAlpha" dx="6" dy="9" result="o"/><feGaussianBlur in="o" stdDeviation="3" result="ob"/>
  <feFlood flood-color="#2E1A00" flood-opacity=".85"/><feComposite in2="ob" operator="in" result="sh"/>
  <feMerge><feMergeNode in="sh"/><feMergeNode in="SourceGraphic"/><feMergeNode in="si"/></feMerge></filter>
 <filter id="emb" x="-5%" y="-5%" width="110%" height="110%">
  <feGaussianBlur in="SourceAlpha" stdDeviation="1.6" result="b"/>
  <feSpecularLighting in="b" surfaceScale="3" specularConstant=".9" specularExponent="16" lighting-color="#FFF3CC" result="s">
   <fePointLight x="120" y="40" z="300"/></feSpecularLighting>
  <feComposite in="s" in2="SourceAlpha" operator="in" result="si"/>
  <feOffset in="SourceAlpha" dx="2" dy="3" result="o"/><feFlood flood-color="#3A2200" flood-opacity=".8"/><feComposite in2="o" operator="in" result="sh"/>
  <feMerge><feMergeNode in="sh"/><feMergeNode in="SourceGraphic"/><feMergeNode in="si"/></feMerge></filter>
 <filter id="inner" x="-5%" y="-5%" width="110%" height="110%">
  <feOffset in="SourceAlpha" dx="-5" dy="-7" result="o"/><feGaussianBlur in="o" stdDeviation="6" result="ob"/>
  <feComposite in="SourceAlpha" in2="ob" operator="out" result="cut"/><feFlood flood-color="#2A1800" flood-opacity=".9"/><feComposite in2="cut" operator="in" result="dk"/>
  <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="dk"/></feMerge></filter>
 <radialGradient id="spec" cx=".3" cy=".22" r=".5"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".55"/><stop offset=".5" stop-color="#FFF6D6" stop-opacity=".12"/><stop offset="1" stop-color="#FFF6D6" stop-opacity="0"/></radialGradient>
 <path id="rimPath" d="M {C} {C} m -296 0 a 296 296 0 1 1 592 0 a 296 296 0 1 1 -592 0"/>
</defs>''')
# body + milled edge
out.append(f'<circle cx="{C}" cy="{C}" r="352" fill="url(#rimG)"/>')
for i in range(220):
    a=2*math.pi*i/220; x1,y1=P(336,a); x2,y2=P(352,a)
    col='#5A3500' if i%2 else '#F6D27A'
    out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="3" opacity=".55"/>')
out.append(f'<circle cx="{C}" cy="{C}" r="336" fill="url(#bandG)"/>')
out.append(f'<circle cx="{C}" cy="{C}" r="333" fill="none" stroke="#FFE9A8" stroke-width="3" opacity=".7"/>')
# rim lettering
txt='그래서비트  ✦  SO BITCOIN  ✦  2026  ✦  그래서비트  ✦  SO BITCOIN  ✦  2026  ✦'
out.append(f'<g filter="url(#emb)"><text font-family="Noto Sans CJK KR, Inter" font-weight="900" font-size="31" letter-spacing="3" fill="#D9A23A"><textPath href="#rimPath" startOffset="0">{txt}</textPath></text></g>')
# beaded ring + recessed field
for i in range(96):
    a=2*math.pi*i/96; x,y=P(262,a)
    out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.2" fill="#F3CB6A" filter="url(#emb)"/>')
out.append(f'<g filter="url(#inner)"><circle cx="{C}" cy="{C}" r="250" fill="url(#faceG)"/></g>')
# blockchain motif: concentric rings of linked blocks
g=['<g filter="url(#emb)" opacity=".55">']
for r,n,s in [(222,40,15),(186,32,14),(150,24,13)]:
    for i in range(n):
        a=2*math.pi*(i+(0.5 if r==186 else 0))/n; x,y=P(r,a); deg=math.degrees(a)
        g.append(f'<rect x="{x-s/2:.1f}" y="{y-s/2:.1f}" width="{s}" height="{s}" rx="2.5" fill="#E8B54A" transform="rotate({deg:.1f} {x:.1f} {y:.1f})"/>')
        a2=2*math.pi*(i+1+(0.5 if r==186 else 0))/n; x2,y2=P(r,a2)
        mx,my=P(r,(a+a2)/2)
        g.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#E8B54A" stroke-width="2.2" opacity=".7"/>')
g.append('</g>'); out+=g
# center symbol
out.append(f'<g filter="url(#bevel)"><text x="{C}" y="{C+128}" text-anchor="middle" font-family="Inter" font-weight="900" font-size="380" fill="url(#symG)" stroke="#4A2B00" stroke-width="5" paint-order="stroke" transform="rotate(14 {C} {C})">₿</text></g>')
# specular sweep + vignette
out.append(f'<circle cx="{C}" cy="{C}" r="352" fill="url(#spec)"/>')
out.insert(1,'<defs><radialGradient id="vig" cx=".78" cy=".82" r=".7"><stop offset="0" stop-color="#1A0E00" stop-opacity=".55"/><stop offset=".6" stop-color="#1A0E00" stop-opacity=".12"/><stop offset="1" stop-color="#1A0E00" stop-opacity="0"/></radialGradient></defs>')
out.append(f'<circle cx="{C}" cy="{C}" r="352" fill="url(#vig)"/>')
out.append('</svg>')
open('/home/claude/w3/fri18/coin/coin.svg','w',encoding='utf-8').write('\n'.join(out))
print('ok')
