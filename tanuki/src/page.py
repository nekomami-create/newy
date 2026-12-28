"""形を焼き直さずに、viewer.html の直しだけを 3d/index.html に入れる"""
from pathlib import Path
H = Path(__file__).resolve().parent; T = 'ホンドタヌキ'
D = '毛並みのあるリアルなホンドタヌキの3Dモデル。夏毛で花の咲く草原に立つ姿と、もふもふの冬毛で雪原に立つ姿を切り替えられる。息をし、まばたきし、あたりを見回し、地面のにおいをかぎ、歩き、跳び、丸くなって寝る。ボタンで歩く・ジャンプ・丸くなるを選べ、軽くたたくか「ぶるぶる」で身ぶるいする。しっぽを振り、「鳴く」で声を出す。「いも」でさつまいもを3口かじり、食べ終わるとにこっと笑う。指やマウスで回したり拡大したりできる。3D raccoon dog, tanuki viewer.'
(H / '3d/index.html').write_text((H / 'viewer.html').read_text(encoding='utf8').replace('__TITLE__', T).replace('__DESC__', D), encoding='utf8')
