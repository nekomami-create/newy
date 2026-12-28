# ホンドタヌキ（元ファイル）

公開ページ: https://nekomami-create.github.io/newy/tanuki/

| ファイル | 役割 |
|---|---|
| `model.py` `figkit.py` | Blender で体・毛・光を作る |
| `web_export.py` | 形と焼いた光を `3d/model.json` `3d/shape.json` に書き出す |
| `run.ps1` | Blender を画面なしで動かす（Windows の Store 版） |
| `viewer.html` | ページ本体。動き・季節・花・雪・鳴き声・オート |
| `page.py` | `viewer.html` を `3d/index.html` に入れる（Blender 不要） |
| `github.py` | 公開用フォルダに書き出し、カード画像とアイコンを撮る |
| `film/` `movie.html` | 動画を作る道具（`plan.py` 流れと姿勢 → `film.py` Blenderで描く → `mux.py` 動画にする）と、動画のページ |
| `check_*.py` | Chrome で動きを撮って確かめる（結果は `3d_check/`） |
| `draft*` `model_v1.py` `model_v2.py` `tanuki_3d*.png` `renders/` | 下書きと途中の版 |

動きや見た目を直す: `viewer.html` を直す → `python page.py` → `python check_move.py` など。
形を直す: `model.py` を直して Blender で焼き直す。

Python に要るもの: Pillow, playwright（Chrome を使う）。

書き出したデータ（`model.json` `shape.json`）は1つ上のフォルダにある。手元で動かす時は `src/3d/` を作ってそこに写し、`python page.py` を実行する。
