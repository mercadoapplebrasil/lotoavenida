# Flat adult busts, viewBox 0 0 240 260
def bust(skin, hair, hairc, cloth, extra='', shirt='#ffffff', acc='', face_extra='', back_hair=''):
    sd = shade(skin)
    return f'''
{back_hair}
<path d="M18 260 Q22 186 120 172 Q218 186 222 260Z" fill="{cloth}"/>
<rect x="104" y="128" width="32" height="52" rx="10" fill="{sd}"/>
<path d="M98 172 L120 200 L142 172 Q130 168 120 168 Q110 168 98 172Z" fill="{shirt}"/>
{extra}
<ellipse cx="78" cy="104" rx="9" ry="14" fill="{sd}"/><ellipse cx="162" cy="104" rx="9" ry="14" fill="{sd}"/>
<path d="M80 92 Q80 46 120 46 Q160 46 160 92 L160 112 Q160 150 120 156 Q80 150 80 112Z" fill="{skin}"/>
{hair_path(hair,hairc)}
<path d="M98 94 q8 -5 15 0 M127 94 q8 -5 15 0" stroke="#3a2a22" stroke-width="3.5" fill="none" stroke-linecap="round"/>
<ellipse cx="106" cy="105" rx="4" ry="4.6" fill="#2a1f1a"/><ellipse cx="134" cy="105" rx="4" ry="4.6" fill="#2a1f1a"/>
<path d="M120 108 Q116 122 121 124" stroke="{sd}" stroke-width="3" fill="none" stroke-linecap="round"/>
<path d="M107 134 Q120 144 133 134" stroke="#8a3b2e" stroke-width="4" fill="none" stroke-linecap="round"/>
{face_extra}{acc}'''
def shade(hexc, f=.85):
    h=hexc.lstrip('#'); r,g,b=[int(h[i:i+2],16) for i in (0,2,4)]
    return '#%02x%02x%02x'%(int(r*f),int(g*f),int(b*f))
def hair_path(kind,c):
    if kind=='short': return f'<path d="M78 96 Q72 40 120 36 Q168 40 162 96 Q158 70 146 62 Q120 74 94 64 Q82 72 78 96Z" fill="{c}"/>'
    if kind=='side': return f'<path d="M78 98 Q70 38 122 34 Q170 38 162 98 Q160 66 150 58 Q112 50 96 70 Q84 78 78 98Z" fill="{c}"/>'
    if kind=='bald': return f'<path d="M79 100 Q78 74 86 66 L88 92Z M161 100 Q162 74 154 66 L152 92Z" fill="{c}"/>'
    if kind=='long': return f'<path d="M76 110 Q66 34 120 32 Q174 34 164 110 Q158 70 140 60 Q120 76 92 70 Q80 84 76 110Z" fill="{c}"/>'
    if kind=='bun': return f'<circle cx="120" cy="30" r="20" fill="{c}"/><path d="M78 98 Q72 40 120 38 Q168 40 162 98 Q156 66 120 60 Q84 66 78 98Z" fill="{c}"/>'
    if kind=='curly': return ''.join(f'<circle cx="{x}" cy="{y}" r="16" fill="{c}"/>' for x,y in [(84,70),(96,50),(118,42),(140,48),(156,66),(160,88),(80,90)])
    return ''
LONG_BACK=lambda c:f'<path d="M70 100 Q64 40 120 34 Q176 40 170 100 L176 190 Q120 206 64 190Z" fill="{c}"/>'
PONY_BACK=lambda c:f'<path d="M150 60 Q196 70 184 150 Q176 120 160 100Z" fill="{c}"/>'
TIE=lambda c:f'<path d="M114 178 L126 178 L130 188 L124 232 L120 238 L116 232 L110 188Z" fill="{c}"/>'
LAPELS=lambda c:f'<path d="M98 172 L120 238 L82 190 L90 174Z M142 172 L120 238 L158 190 L150 174Z" fill="{c}"/>'
GLASSES='<circle cx="106" cy="105" r="13" fill="none" stroke="#2a1f1a" stroke-width="3.5"/><circle cx="134" cy="105" r="13" fill="none" stroke="#2a1f1a" stroke-width="3.5"/><path d="M119 104 h2" stroke="#2a1f1a" stroke-width="3.5"/>'
MUST=lambda c:f'<path d="M104 128 Q120 120 136 128 Q128 134 120 130 Q112 134 104 128Z" fill="{c}"/>'
BEARD=lambda c:f'<path d="M82 112 Q84 156 120 160 Q156 156 158 112 Q150 140 120 146 Q90 140 82 112Z" fill="{c}"/>'
STRAW='<ellipse cx="120" cy="58" rx="76" ry="14" fill="#d9b25c"/><path d="M84 58 Q86 20 120 18 Q154 20 156 58Z" fill="#e6c472"/><rect x="85" y="44" width="70" height="9" fill="#8a5a2b"/>'
CAP=lambda c:f'<path d="M80 74 Q82 36 120 34 Q158 36 160 74Z" fill="{c}"/><path d="M150 70 Q188 70 196 80 L150 80Z" fill="{c}"/>'
APRON=lambda c:f'<path d="M92 190 L148 190 L156 260 L84 260Z" fill="{c}"/><path d="M92 190 L104 172 M148 190 L136 172" stroke="{c}" stroke-width="5"/>'
STRIPE=lambda c:f'<path d="M30 226 H210" stroke="{c}" stroke-width="14"/>'
PEARLS=''.join(f'<circle cx="{120+50*__import__("math").cos(a/10)}" cy="{176+16*__import__("math").sin(a/10)}" r="4" fill="#fff" stroke="#ddd"/>' for a in range(3,29,2))
