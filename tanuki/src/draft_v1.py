"""たぬきの下書き。python draft_v1.py で draft_v1.svg と draft_v1.png を作る(playwright の入った Python で動かす)"""
from pathlib import Path
import math
INK, FUR, FUR2, DARK, CREAM = '#231a1c', '#a58763', '#7d6246', '#43332b', '#f0e2c8'
GREEN, GREEN2, VINE, GOLD = '#3f6b4c', '#2c4d38', '#dfe8cf', '#d9a94e'
O = []
def p(d, f='none', w=8, s=INK, x=''): O.append(f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {x}/>')
def el(x, y, a, b, f, w=8, r=0, x_=''): O.append(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{f}" stroke="{INK}" stroke-width="{w}" transform="rotate({r} {x} {y})" {x_}/>')
def both(fn): fn(); O.append('<g transform="translate(1200 0) scale(-1 1)">'); fn(); O.append('</g>')
def sym(start, segs):  # 右半分から左右対称の輪郭
    P = [start] + [(s[i], s[i + 1]) for s in segs for i in (0, 2, 4)]; m = [(1200 - x, y) for x, y in P][::-1]
    c = lambda q: ''.join('C' + ' '.join(f'{x} {y}' for x, y in q[i:i + 3]) for i in range(1, len(q), 3)); return f'M{start[0]} {start[1]}' + c(P) + c(m) + 'Z'
HEAD = sym((600, 250), [(735, 246, 820, 310, 848, 416), (862, 476, 914, 520, 940, 566), (918, 572, 908, 576, 900, 582), (918, 606, 924, 622, 928, 640), (900, 640, 880, 646, 862, 654), (806, 738, 700, 768, 600, 768)])
BODY = sym((600, 730), [(700, 730, 780, 770, 820, 860), (890, 980, 900, 1110, 880, 1220), (858, 1350, 760, 1412, 600, 1412)])
spiral = lambda cx, cy, r, d, a0: 'M' + 'L'.join(f'{cx + d * r * (1 - t / 34) * math.cos(a0 + t * .3):.1f} {cy + r * (1 - t / 34) * math.sin(a0 + t * .3):.1f}' for t in range(33))
vine = f'<path d="M0 65C22 30 43 30 65 65S108 100 130 65M65 0C100 22 100 43 65 65S30 108 65 130"/><path d="{spiral(26, 26, 17, 1, 1.0)}"/><path d="{spiral(108, 106, 17, -1, -2.0)}"/><path d="{spiral(26, 98, 15, 1, -1.2)}"/><path d="{spiral(110, 34, 15, -1, 1.2)}"/>'
O.append(f'''<defs><linearGradient id="bg" x2="0" y2="1"><stop offset="0" stop-color="#f3d9b4"/><stop offset=".55" stop-color="#f5e8d6"/><stop offset="1" stop-color="#dfe3ea"/></linearGradient>
<radialGradient id="hd" cx=".45" cy=".2" r=".9"><stop offset="0" stop-color="#bb9d77"/><stop offset=".6" stop-color="{FUR}"/><stop offset="1" stop-color="{FUR2}"/></radialGradient>
<radialGradient id="bl" cx=".45" cy=".35" r=".75"><stop offset="0" stop-color="#fbf1dc"/><stop offset="1" stop-color="#e3cfab"/></radialGradient>
<linearGradient id="tk" x2="1"><stop offset="0" stop-color="#9b6a43"/><stop offset=".4" stop-color="#c08c5c"/><stop offset="1" stop-color="#74492c"/></linearGradient>
<pattern id="kr" width="130" height="130" patternUnits="userSpaceOnUse"><rect width="130" height="130" fill="{GREEN}"/><g fill="none" stroke="{VINE}" stroke-width="5" stroke-linecap="round">{vine}</g></pattern>
<clipPath id="ch"><path d="{HEAD}"/></clipPath></defs><rect width="1200" height="1600" fill="url(#bg)"/><ellipse cx="600" cy="1486" rx="350" ry="36" fill="#8d7f86" opacity=".35"/>''')
# しっぽ: 太くて先だけ黒い(輪の模様はアライグマなので入れない)
T = 'M450 1330C380 1420 250 1440 170 1370C100 1310 78 1200 106 1126C126 1070 190 1052 236 1090C274 1124 280 1186 300 1220C330 1262 380 1260 430 1230Z'
O.append(f'<clipPath id="ct"><path d="{T}"/></clipPath>'); p(T, 'url(#hd)'); O.append(f'<g clip-path="url(#ct)">'); p('M60 1040H340V1130L296 1176L268 1160L240 1196L206 1172L172 1206L142 1178L100 1210L60 1190Z', DARK, 0); O.append('</g>'); p(T); p('M190 1290Q214 1330 254 1344M286 1296Q306 1326 344 1332M160 1250Q166 1276 180 1292', w=5)
def leg():
    p('M650 1370C640 1420 640 1450 650 1470Q720 1500 806 1470C816 1430 800 1390 790 1350Z', DARK); p('M700 1484V1458M744 1484V1458', w=5)
both(leg); p(BODY, 'url(#hd)'); el(600, 1120, 214, 254, 'url(#bl)', 0)
p('M596 1192Q602 1204 610 1194', w=6); p('M470 1290Q486 1306 506 1310M700 1312Q722 1306 736 1288M560 1352Q600 1362 640 1352', w=4, s='#b99b70')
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
# 首の毛
p('M452 738Q470 792 508 800Q520 826 556 822Q600 850 644 822Q680 826 692 800Q730 792 748 738Z', CREAM)
# 耳
def ear(): p('M722 300C722 232 772 196 824 214C876 236 880 306 834 366Z', DARK); p('M762 304C762 262 794 240 822 254C848 270 846 312 822 344Z', '#c9a284', 5)
both(ear)
# 頭
p(HEAD, 'url(#hd)'); O.append('<g clip-path="url(#ch)">')
p(sym((600, 560), [(680, 580, 760, 640, 960, 590), (960, 700, 800, 800, 600, 800)]), CREAM, 0)
def face():
    p('M640 474C664 424 762 416 822 474C800 452 700 440 640 486Z', '#cfb48c', 0)
    p('M640 512C656 454 760 442 806 500C842 546 872 606 868 664C822 676 756 656 712 616C672 582 634 556 640 512Z', DARK, 0)
both(face); p(sym((600, 548), [(664, 548, 718, 588, 722, 640), (724, 700, 664, 736, 600, 736)]), '#fbf3e2', 0); O.append('</g>'); p(HEAD)
p('M352 470L390 480M344 500L380 506M848 470L810 480M856 500L820 506', w=5); p('M560 268L566 300M600 262V300M640 268L634 300', w=5)
# 目: 半分閉じた、とぼけた垂れ目
def eye():
    O.append('<clipPath id="ce"><path d="M654 512Q704 476 768 524Q764 574 712 574Q662 570 654 512Z"/></clipPath>'); p('M654 512Q704 476 768 524Q764 574 712 574Q662 570 654 512Z', '#fbf8f0', 0)
both(eye)
for cx in (490, 706):
    s = cx > 600; O.append(f'<g clip-path="url(#ce)"' + ('' if s else ' transform="translate(1200 0) scale(-1 1)"') + '>'); X = cx if s else 1200 - cx
    O.append(f'<circle cx="{X}" cy="530" r="34" fill="#6b3f1f"/><circle cx="{X}" cy="530" r="23" fill="#120c0c"/><circle cx="{X - 11 if s else X + 11}" cy="518" r="8" fill="#fff"/></g>')
both(lambda: (p('M642 516Q704 470 782 530', w=15), p('M664 556Q700 586 758 560', w=6), p('M656 474Q704 442 768 474', w=5, s='#8a6f58')))
# 鼻と口、ひげ
p('M552 588Q600 566 648 588Q650 624 600 638Q550 624 552 588Z', '#2a2022', 6); O.append('<ellipse cx="584" cy="592" rx="15" ry="6" fill="#fff" opacity=".75"/>')
p('M600 638V664M520 654Q540 704 600 664Q664 712 696 640', w=8); p('M688 640L706 634', w=7)
both(lambda: p('M730 650L800 640M732 672L798 680', w=4))
# 葉っぱ
O.append('<g transform="translate(612 250) rotate(-16)">'); p('M0 0C-70 -14 -92 -70 -70 -128C-30 -120 -10 -100 0 -84C14 -104 40 -118 76 -116C88 -60 62 -10 0 0Z' if 0 else 'M0 6C-84 -6 -120 -62 -124 -96C-70 -128 30 -120 116 -40C96 -10 50 12 0 6Z', '#6f9440'); p('M112 -40C60 -56 -20 -74 -96 -88M112 -40L148 -22M50 -56L34 -92M50 -56L20 -18M0 -68L-18 -100M0 -68L-36 -30', w=5); O.append('</g>')
H = Path(__file__).resolve().parent; svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 60 1200 1500" width="1200" height="1500">' + '\n'.join(O) + '</svg>'
(H / 'draft_v1.svg').write_text(svg, encoding='utf8')
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome'); g = b.new_page(viewport=dict(width=1200, height=1500)); g.set_content(f'<body style="margin:0">{svg}'); g.screenshot(path=str(H / 'draft_v1.png')); b.close()
