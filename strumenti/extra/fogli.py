#!/usr/bin/env python3
"""Foglio di fotogrammi con il tempo, per scegliere i momenti di una clip.
python3 fogli.py clip.mp4 foglio.jpg [da=0] [durata=tutta] [fotogrammi_al_secondo]
Prima tutta la clip (uno ogni 4-6 s), poi 2-3 al secondo sui tratti buoni. Esce un file ogni 48 fotogrammi: foglio_1.jpg, foglio_2.jpg..."""
import subprocess, sys
a = sys.argv[1:]
if len(a) < 2: sys.exit(__doc__)
D = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',a[0]], capture_output=True, text=True).stdout)
s = float(a[2]) if len(a) > 2 else 0; d = float(a[3]) if len(a) > 3 else D - s; q = float(a[4]) if len(a) > 4 else 48 / d
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s),'-t',str(d),'-i',a[0],'-map','0:v:0','-vf',f"fps={q},scale=320:-2,drawtext=text='{s:g}+%{{pts\\:flt}}':fontsize=16:fontcolor=yellow:box=1:boxcolor=black:x=4:y=4,tile=8x6",'-q:v','4',a[1].rsplit('.',1)[0] + '_%d.jpg'], check=True)
print('durata clip', round(D, 1), '- un fotogramma ogni', round(1/q, 2), 's')
