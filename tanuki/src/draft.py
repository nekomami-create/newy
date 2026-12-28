"""たぬきの下書き。python draft.py で draft.svg と draft.png を作る(playwright の入った Python で動かす)"""
from pathlib import Path
import math
INK, FUR, FUR2, DARK, PATCH, CREAM = '#2a1d1b', '#bb986d', '#94714d', '#4a372d', '#5f4637', '#f4e6cb'
GREEN, GREEN2, VINE, GOLD = '#3f6b4c', '#2c4d38', '#dfe8cf', '#d9a94e'
O = []
def p(d, f='none', w=8, s=INK, x=''): O.append(f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {x}/>')
def el(x, y, a, b, f, w=8, r=0, x_=''): O.append(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{f}" stroke="{INK}" stroke-width="{w}" transform="rotate({r} {x} {y})" {x_}/>')
def both(fn): fn(); O.append('<g transform="translate(1200 0) scale(-1 1)">'); fn(); O.append('</g>')
def sym(start, segs):  # 右半分から左右対称の輪郭
    P = [start] + [(s[i], s[i + 1]) for s in segs for i in (0, 2, 4)]; m = [(1200 - x, y) for x, y in P][::-1]
    c = lambda q: ''.join('C' + ' '.join(f'{x} {y}' for x, y in q[i:i + 3]) for i in range(1, len(q), 3)); return f'M{start[0]} {start[1]}' + c(P) + c(m) + 'Z'
HEAD = sym((600, 246), [(764, 246, 872, 336, 892, 462), (902, 520, 936, 560, 944, 618), (916, 618, 902, 622, 890, 630), (846, 728, 736, 770, 600, 770)])
BODY = sym((600, 730), [(710, 730, 790, 790, 824, 890), (872, 1010, 884, 1110, 864, 1200), (838, 1320, 744, 1372, 600, 1372)])
spiral = lambda cx, cy, r, d, a0: 'M' + 'L'.join(f'{cx + d * r * (1 - t / 34) * math.cos(a0 + t * .3):.1f} {cy + r * (1 - t / 34) * math.sin(a0 + t * .3):.1f}' for t in range(33))
vine = f'<path d="M0 65C22 30 43 30 65 65S108 100 130 65M65 0C100 22 100 43 65 65S30 108 65 130"/><path d="{spiral(26, 26, 17, 1, 1.0)}"/><path d="{spiral(108, 106, 17, -1, -2.0)}"/><path d="{spiral(26, 98, 15, 1, -1.2)}"/><path d="{spiral(110, 34, 15, -1, 1.2)}"/>'
O.append(f'''<defs><linearGradient id="bg" x2="0" y2="1"><stop offset="0" stop-color="#f3d9b4"/><stop offset=".55" stop-color="#f5e8d6"/><stop offset="1" stop-color="#dfe3ea"/></linearGradient>
<radialGradient id="hd" cx=".45" cy=".2" r=".9"><stop offset="0" stop-color="#cfae82"/><stop offset=".6" stop-color="{FUR}"/><stop offset="1" stop-color="{FUR2}"/></radialGradient>
<radialGradient id="bl" cx=".45" cy=".35" r=".75"><stop offset="0" stop-color="#fbf1dc"/><stop offset="1" stop-color="#e3cfab"/></radialGradient>
<linearGradient id="tk" x2="1"><stop offset="0" stop-color="#9b6a43"/><stop offset=".4" stop-color="#c08c5c"/><stop offset="1" stop-color="#74492c"/></linearGradient>
<pattern id="kr" width="130" height="130" patternUnits="userSpaceOnUse"><rect width="130" height="130" fill="{GREEN}"/><g fill="none" stroke="{VINE}" stroke-width="5" stroke-linecap="round">{vine}</g></pattern>
<linearGradient id="tl" x1=".75" y1="1" x2=".2" y2="0"><stop offset="0" stop-color="#bb986d"/><stop offset=".45" stop-color="#94714d"/><stop offset="1" stop-color="#4a372d"/></linearGradient><clipPath id="cb"><path d="{BODY}"/></clipPath><radialGradient id="ey" cx=".5" cy=".85" r=".8"><stop offset="0" stop-color="#8a5630"/><stop offset=".45" stop-color="#2a1712"/><stop offset="1" stop-color="#120b0b"/></radialGradient><clipPath id="ch"><path d="{HEAD}"/></clipPath></defs><rect width="1200" height="1600" fill="url(#bg)"/><ellipse cx="600" cy="1452" rx="330" ry="36" fill="#8d7f86" opacity=".35"/>''')
# しっぽ: 短くて太い。輪の模様はなく、先へ向かって自然に黒くなる
p('M470 1330C400 1400 280 1410 210 1344C150 1286 136 1190 176 1130C214 1080 282 1090 316 1136C344 1176 356 1216 440 1220Z', 'url(#tl)'); p('M226 1270Q244 1306 276 1322M300 1262Q316 1290 346 1300', w=5)
def leg():
    p('M640 1330C626 1376 622 1410 634 1440Q706 1472 792 1440C806 1400 800 1360 784 1322Z', DARK); p('M688 1452V1428M734 1452V1428', w=5)
both(leg); p(BODY, 'url(#hd)'); O.append('<g clip-path="url(#cb)">'); el(600, 1112, 196, 222, 'url(#bl)', 0)
p('M380 720H820V900C760 900 730 880 700 892C672 912 650 890 628 906Q600 922 572 906C550 890 528 912 500 892C470 880 440 900 380 900Z', DARK, 0); O.append('</g>'); p(BODY)   # 前足から肩、胸へ続く黒い帯
p('M596 1180Q602 1192 610 1182', w=6); p('M556 1300Q600 1312 644 1300', w=4, s='#c9a878')
O.append('<g transform="translate(600 742) scale(.96 .9) translate(-600 -742)">')
# はんてん
def coat():
    p('M660 742C780 750 862 850 890 980C912 1090 930 1200 926 1296C880 1326 820 1336 768 1326C826 1200 826 960 660 742Z', 'url(#kr)')
    p('M640 744L690 740C838 930 850 1190 796 1330L752 1326C808 1190 790 940 640 744Z', '#2b2530', 7)
both(coat)
# 画面右の腕: とっくりを下げる
p('M948 1130C950 1160 956 1170 962 1186', w=7, s='#c9a25a')
p('M938 1186H990L986 1216C1040 1240 1062 1290 1058 1344C1054 1402 1020 1424 964 1424C908 1424 874 1402 870 1344C866 1290 888 1240 942 1216Z', 'url(#tk)')
p('M876 1300C900 1240 930 1226 944 1218H984C1030 1238 1052 1274 1057 1310C1040 1304 1036 1340 1018 1336C1004 1332 1004 1306 986 1308C970 1310 972 1356 950 1354C930 1352 932 1312 914 1310C900 1308 890 1322 876 1300Z', '#efe6d2', 5)
p('M936 1212H992', w=13, s='#231a1c'); p('M936 1212H992', w=7, s='#c9a25a')
el(934, 1120, 50, 44, DARK, 8, 12); p('M918 1158Q914 1142 918 1130M944 1160Q944 1144 946 1132', w=5)
p('M786 800C890 830 968 930 1000 1064Q930 1112 846 1108C840 1030 812 960 772 900Z', 'url(#kr)'); p('M1000 1064Q930 1112 846 1108L844 1084Q924 1084 992 1040Z', '#2b2530', 6)
# 画面左の腕: お腹をぽんとたたく
p('M452 1010C490 988 540 992 562 1022C580 1052 556 1084 520 1086C490 1088 462 1084 446 1076Z', DARK); p('M534 1080Q544 1068 542 1054M556 1064Q560 1052 556 1040', w=5)
p('M414 800C310 840 236 940 244 1040C250 1112 390 1132 480 1096C466 1062 466 1020 478 980C436 976 424 940 430 900Z', 'url(#kr)'); p('M480 1096C466 1062 466 1020 478 980L452 974C438 1016 438 1064 450 1106Z', '#2b2530', 6)
O.append('</g>')
# 耳: 小さく丸く、ふちが黒い
def ear(): p('M738 316C726 238 772 206 822 222C876 242 884 312 836 372Z', DARK); p('M772 312C768 270 796 252 822 264C848 278 846 320 822 350Z', '#d9ab8c', 0)
both(ear)
# 頭
p(HEAD, 'url(#hd)'); O.append('<g clip-path="url(#ch)">')
def face():
    p('M664 520C672 462 734 446 784 478C838 514 872 592 868 664C864 712 820 716 784 696C736 670 694 634 676 596C664 570 660 546 664 520Z', PATCH, 0)
    el(704, 432, 36, 17, '#e3c99f', 0, 8)
both(face)
p(sym((600, 640), [(660, 640, 700, 610, 740, 610), (800, 640, 850, 650, 860, 668), (800, 752, 700, 790, 600, 790)]), PATCH, 0)   # 目のまわりの黒は、口の横からあごの下までつながる
p(sym((600, 556), [(648, 556, 692, 596, 696, 646), (698, 700, 654, 726, 600, 726)]), CREAM, 0)
both(lambda: el(774, 652, 34, 17, '#e58f7c', 0, 0, 'opacity=".6"')); O.append('</g>'); p(HEAD)
p('M568 274L574 304M600 268V304M632 274L626 304', w=5)
# 目: まるくて大きい黒目
for s in (-1, 1):
    x = 600 + s * 128; el(x, 554, 50, 56, 'url(#ey)', 5); O.append(f'<circle cx="{x - 16}" cy="532" r="17" fill="#fff"/><circle cx="{x + 17}" cy="580" r="8" fill="#fff" opacity=".85"/>')
# 鼻と口、ひげ(黒くて目立たない)
p('M552 662Q576 688 600 666Q624 688 648 662Q640 716 600 716Q560 716 552 662Z', '#8c2f35', 7); p('M578 702Q600 684 622 702Q612 712 600 712Q588 712 578 702Z', '#ee8f8b', 0); p('M600 666V642M540 652Q570 694 600 666Q630 694 660 652', w=8)
p('M564 612Q600 594 636 612Q636 638 600 648Q564 638 564 612Z', '#2a2022', 6); O.append('<ellipse cx="586" cy="614" rx="12" ry="5" fill="#fff" opacity=".75"/>')
both(lambda: p('M694 656L732 650M692 676L730 682', w=4))
# 葉っぱ
O.append('<g transform="translate(612 250) rotate(-16)">'); p('M0 0C-70 -14 -92 -70 -70 -128C-30 -120 -10 -100 0 -84C14 -104 40 -118 76 -116C88 -60 62 -10 0 0Z' if 0 else 'M0 6C-84 -6 -120 -62 -124 -96C-70 -128 30 -120 116 -40C96 -10 50 12 0 6Z', '#6f9440'); p('M112 -40C60 -56 -20 -74 -96 -88M112 -40L148 -22M50 -56L34 -92M50 -56L20 -18M0 -68L-18 -100M0 -68L-36 -30', w=5); O.append('</g>')
H = Path(__file__).resolve().parent; svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 60 1200 1500" width="1200" height="1500">' + '\n'.join(O) + '</svg>'
(H / 'draft.svg').write_text(svg, encoding='utf8')
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome'); g = b.new_page(viewport=dict(width=1200, height=1500)); g.set_content(f'<body style="margin:0">{svg}'); g.screenshot(path=str(H / 'draft.png')); b.close()
