"""描いたコマに鳴き声を付けて動画にする。python mux.py [間引き=1] [出力名=tanuki.mp4]"""
import json, subprocess, sys; from pathlib import Path
import imageio_ffmpeg
from PIL import Image
H = Path(__file__).resolve().parent; k = int(sys.argv[1]) if len(sys.argv) > 1 else 1; out = H / (sys.argv[2] if len(sys.argv) > 2 else 'tanuki.mp4'); J = json.loads((H / 'data/film.json').read_text()); n, fps = J['n'], J['fps']; dur = n / fps
F = [H / f'frames/f{i:04d}.jpg' for i in range(0, n, k)]; miss = [f.name for f in F if not f.exists()]; assert not miss, (len(miss), miss[:5])
p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', str(fps / k), '-i', '-', '-i', str(H / 'data/cry.wav'), '-filter_complex', f'[0:v]fade=t=in:st=0:d=0.5,fade=t=out:st={dur - 1.2}:d=1.2,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v];[1:a]adelay={int(J["cry"] * 1000)}:all=1,aresample=48000,volume=0.8,apad=whole_dur={dur}[a]', '-map', '[v]', '-map', '[a]', '-t', str(dur),
     '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.0', '-crf', '27', '-preset', 'slower', '-maxrate', '6M', '-bufsize', '12M', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
for f in F: p.stdin.write(f.read_bytes())
p.stdin.close(); assert p.wait() == 0; Image.open(H / 'frames/f0432.jpg').save(H / 'movie.jpg', quality=88); print(out.name, round(out.stat().st_size / 1e6, 1), 'MB', dur, '秒')
