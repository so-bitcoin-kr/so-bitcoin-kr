# 티커를 새긴 은색 3D 코인. python3 make_coin_ticker_3d.py WAVES out.png 420 24 0.02,0.16,0.60(바탕색)
# (로고를 쓰지 않고 티커 글자만 새김. 비트코인 금색 코인과 구분하려고 은색)
import sys,os
T,OUT,RES,SPP=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
C=sys.argv[5] if len(sys.argv)>5 else '0.05,0.06,0.09'
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'make_coin_3d.py'),encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a; s=s.replace(a,b)
r("M_POL = gold('polished', 0.12, (1.0, 0.70, 0.26))","M_POL = gold('polished', 0.12, (0.86, 0.90, 0.97))")
r("M_RIM = gold('rim', 0.18, (1.0, 0.68, 0.24))","M_RIM = gold('rim', 0.18, (0.80, 0.84, 0.92))")
r("M_FIELD = gold('field', 0.30, (0.95, 0.60, 0.18), noise=0.25)","M_FIELD = gold('field', 0.36, (%s), noise=0.25)"%C)
r("M_SYM = gold('sym', 0.22, (1.0, 0.74, 0.30))","M_SYM = gold('sym', 0.30, (1.0, 1.0, 1.0)); _b=M_SYM.node_tree.nodes['Principled BSDF']; _b.inputs['Emission Color'].default_value=(1,1,1,1); _b.inputs['Emission Strength'].default_value=0.55")
r("cu.body = '\\u20bf'","cu.body = '%s'"%T)
r("sym.rotation_euler = (0, 0, math.radians(-14))","cu.size=0.60; bpy.context.view_layer.update(); cu.size=min(0.60,0.60*1.42/sym.dimensions.x); sym.rotation_euler = (0, 0, math.radians(26))")
r("NT = 30","NT = 0")
sys.argv=['x','--',OUT,RES,SPP]
exec(compile(s,'coin','exec'))
