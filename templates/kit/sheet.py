# 완성 영상에서 0.5초마다 한 장씩 뽑아 한 장으로 모은다. python3 kit/sheet.py mon reel.mp4 out.jpg
import sys,subprocess,glob,os,shutil
from PIL import Image
B='/home/claude/w3/week1228/'; d,v,o=sys.argv[1:4]; t='/tmp/_sheet'; shutil.rmtree(t,ignore_errors=True); os.makedirs(t)
subprocess.run(['ffmpeg','-v','error','-i',B+d+'/'+v,'-vf','fps=2,scale=216:384',t+'/%03d.jpg'],check=True); F=sorted(glob.glob(t+'/*.jpg')); c=10; r=-(-len(F)//c); W=Image.new('RGB',(c*216,r*384),'#333')
for i,f in enumerate(F): W.paste(Image.open(f),((i%c)*216,(i//c)*384))
W.save(B+d+'/'+o,quality=88); print(len(F),W.size)
