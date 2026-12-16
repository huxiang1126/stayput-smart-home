"""Stayput 家具与智能设备库：按真实尺寸用代码建模（huxiang-product-3d 的 pk 工具包），每件一个对象，导出 GLB 给网页用。
- 家具：原点在底面中心，正面朝 -Y（导出后在网页里是 +Z）。
- 墙上的设备：原点在贴墙那一面的中心，往 -Y 伸出来；吊顶上的设备：原点在顶面中心，往下挂。
- 会亮、会显示的部件用固定的材质名（Light diffuser / TV screen / AC display / Speaker ring …），网页按名字控制。
用法: blender -b --factory-startup -P lib.py -- --part furniture|devices [--preview] [--glb]
"""
import math, os, sys
sys.path.insert(0, "/Volumes/HX/claude video/huxiang-product-3d/kit")
import pk as K

opts = K.args()
PART = opts.get("part", "furniture")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
K.reset()


def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


P = K.pbr
OAK = P("Oak", srgb("#B88A5E"), 0.55)
WALNUT = P("Walnut", srgb("#5B3A26"), 0.5)
FAB = P("Fabric oat", srgb("#CFC6B6"), 0.95)
TAUPE = P("Fabric taupe", srgb("#9C8C7C"), 0.95)
RUST = P("Fabric rust", srgb("#A4502A"), 0.9)
MUST = P("Fabric mustard", srgb("#C9952B"), 0.9)
LINEN = P("Linen white", srgb("#EEEBE4"), 0.9)
BLACK = P("Black metal", srgb("#1C1C1E"), 0.42, 0.8)
WHITE = P("White plastic", srgb("#F2F1EE"), 0.35)
LACQ = P("White lacquer", srgb("#EDEAE3"), 0.3)
STONE = P("Stone top", srgb("#E4E0D8"), 0.28)
CERAM = P("Ceramic", srgb("#F4F3F0"), 0.15)
DARK = P("Dark gap", srgb("#2A2826"), 0.8)
GLASS = P("Mirror", srgb("#B9C4CC"), 0.05, 1.0)
TERRA = P("Terracotta", srgb("#B5663E"), 0.8)
LEAF = P("Leaf", srgb("#4E7A45"), 0.7)
ALU = P("Aluminium", srgb("#C9CCD0"), 0.3, 1.0)
# 网页里要单独控制的材质
DIFF = P("Light diffuser", srgb("#F6F3EC"), 0.6)
TVS = P("TV screen", srgb("#08090C"), 0.15)
ACD = P("AC display", srgb("#20242A"), 0.3)
RING = P("Speaker ring", srgb("#3A3E46"), 0.4)
PANEL = P("Panel screen", srgb("#0B0D12"), 0.12)
PAD = P("Lock pad", srgb("#111317"), 0.2)
LENS = P("Camera lens", srgb("#0A0B0E"), 0.1)
LED = P("Status LED", srgb("#3A3E46"), 0.4)
LAMP = P("Lamp shade", srgb("#EFE8DA"), 0.9)
HEAT = P("Heater lamp", srgb("#F2EEE6"), 0.5)

GRID = []                     # 预览时排成一排
def item(name, objs, where="bottom"):
    o = K.join(name, objs, where=where)
    GRID.append(o)
    return o


def furniture():
    B = K.box; C = K.cyl
    # 三人沙发 2200 × 920 × 820
    item("F_sofa", [B("sofa base", (0, 0, .25), (2.18, .9, .22), FAB, .02)]
         + [C("sofa leg", (x, y, .05), .02, .1, WALNUT, verts=16) for x in (-1.0, 1.0) for y in (-.36, .36)]
         + [B("seat cushion", (x, -.07, .44), (.66, .64, .16), FAB, .045) for x in (-.68, 0, .68)]
         + [B("back cushion", (x, .27, .66), (.66, .2, .42), FAB, .06, rot=(-.16, 0, 0)) for x in (-.68, 0, .68)]
         + [B("sofa arm", (x, 0, .36), (.16, .92, .56), FAB, .05) for x in (-1.02, 1.02)]
         + [B("sofa back", (0, .38, .56), (2.2, .16, .52), FAB, .04)]
         + [B("pillow", (-.72, .15, .66), (.44, .14, .44), RUST, .06, rot=(-.2, 0, .1)), B("pillow", (.76, .15, .64), (.42, .13, .42), MUST, .06, rot=(-.2, 0, -.08))])
    # 茶几 1200 × 600 × 400
    item("F_coffee", [B("table top", (0, 0, .3825), (1.2, .6, .035), OAK, .006), B("table shelf", (0, 0, .12), (1.1, .5, .02), OAK, .004)]
         + [B("table leg", (x, y, .19), (.035, .035, .38), BLACK, .003) for x in (-.56, .56) for y in (-.26, .26)])
    # 电视柜 2000 × 400 × 480
    item("F_tvstand", [B("cabinet", (0, 0, .28), (2.0, .4, .4), WALNUT, .008)]
         + [B("door gap", (x, -.2005, .28), (.004, .002, .36), DARK, 0) for x in (-.5, 0, .5)]
         + [C("stand leg", (x, y, .04), .016, .08, BLACK, verts=12) for x in (-.92, .92) for y in (-.15, .15)])
    # 餐桌 1800 × 900 × 750
    item("F_dtable", [B("dining top", (0, 0, .7325), (1.8, .9, .035), OAK, .006), B("apron", (0, 0, .67), (1.62, .74, .08), OAK, .004)]
         + [B("dining leg", (x, y, .3575), (.06, .06, .715), OAK, .004) for x in (-.82, .82) for y in (-.37, .37)])
    # 餐椅 460 × 500 × 820
    item("F_chair", [B("chair seat", (0, 0, .45), (.46, .46, .035), OAK, .005), B("chair pad", (0, -.01, .48), (.42, .4, .03), RUST, .012)]
         + [C("chair leg", (x, y, .225), .016, .45, OAK, verts=12) for x in (-.2, .2) for y in (-.2, .2)]
         + [B("chair post", (x, .21, .65), (.03, .03, .4), OAK, .004) for x in (-.2, .2)] + [B("chair back", (0, .215, .77), (.43, .025, .13), OAK, .006)])
    # 双人床 1800 × 2000 床垫，床架 1920 × 2120，床头 1050 高
    item("F_bed", [B("bed frame", (0, -.04, .14), (1.92, 2.12, .28), WALNUT, .01), B("mattress", (0, -.04, .37), (1.8, 2.0, .2), LINEN, .05),
                   B("duvet", (0, -.36, .5), (1.86, 1.42, .07), LINEN, .03), B("bed throw", (0, -.86, .54), (1.9, .42, .03), RUST, .012),
                   B("headboard", (0, 1.06, .53), (1.96, .09, 1.06), TAUPE, .03)]
         + [B("pillow", (x, .72, .55), (.62, .4, .14), LINEN, .06) for x in (-.46, .46)])
    # 床头柜 480 × 400 × 500 + 台灯
    item("F_ns", [B("nightstand", (0, 0, .3), (.48, .4, .42), WALNUT, .008), B("drawer gap", (0, -.2005, .36), (.44, .002, .004), DARK, 0)]
         + [C("ns leg", (x, y, .045), .012, .09, BLACK, verts=12) for x in (-.2, .2) for y in (-.16, .16)]
         + [C("lamp base", (.1, .05, .61), .055, .2, CERAM, verts=32), C("lamp shade", (.1, .05, .79), .14, .17, LAMP, verts=48, r2=.1)])
    # 衣柜 1600 × 600 × 2300
    item("F_wardrobe", [B("wardrobe", (0, 0, 1.15), (1.6, .6, 2.3), LACQ, .006)]
         + [B("door gap", (x, -.3005, 1.15), (.004, .002, 2.24), DARK, 0) for x in (-.267, .267)]
         + [B("handle", (x, -.31, 1.12), (.012, .02, .34), BLACK, .002) for x in (-.29, -.245, .245)])
    # 厨房地柜 1000 × 600 × 900（网页里按长度拉伸）
    item("F_counter", [B("plinth", (0, .02, .05), (.98, .52, .1), DARK, .003), B("base cabinet", (0, 0, .46), (1.0, .58, .72), LACQ, .004),
                       B("worktop", (0, -.01, .88), (1.0, .62, .04), STONE, .004), B("door gap", (0, -.2905, .46), (.004, .002, .68), DARK, 0),
                       B("handle", (-.12, -.3, .78), (.16, .02, .012), BLACK, .002), B("handle", (.12, -.3, .78), (.16, .02, .012), BLACK, .002)])
    # 浴室柜 800 × 500 × 850 + 镜子
    item("F_vanity", [B("vanity", (0, 0, .55), (.8, .48, .5), OAK, .006), B("basin top", (0, -.01, .83), (.8, .5, .06), CERAM, .012),
                      B("basin", (0, -.03, .855), (.46, .32, .01), P("Basin water", srgb("#DDE3E6"), .05), 0),
                      K.tube("faucet", [(0, .17, .86), (0, .17, .98), (0, .07, 1.0)], .012, ALU),
                      B("mirror frame", (0, .23, 1.5), (.62, .02, .82), BLACK, .003), B("mirror", (0, .218, 1.5), (.58, .004, .78), GLASS, 0)])
    # 马桶 380 × 680 × 780
    item("F_toilet", [K.blob("bowl", (0, -.1, .25), (.19, .29, .17), CERAM, sub=2, smooth=True), C("pedestal", (0, -.02, .11), .13, .22, CERAM, verts=32, r2=.15),
                      B("seat", (0, -.12, .41), (.38, .48, .025), CERAM, .02), B("tank", (0, .22, .58), (.38, .17, .38), CERAM, .03)])
    # 绿植 Ø500 × 1200
    item("F_plant", [K.lathe("pot", [(0, .16), (.42, .2), (.42, .18), (.04, .145), (.04, .0)], TERRA, segments=40)]
         + [K.blob("leaves", (math.cos(a) * .14, math.sin(a) * .14, .75 + .18 * (k % 2)), (.22, .22, .26), LEAF, sub=1, jitter=.18, seed=k) for k, a in enumerate([0, 2.1, 4.2, 1.0, 3.1])]
         + [K.blob("leaves top", (0, 0, 1.05), (.2, .2, .22), LEAF, sub=1, jitter=.2, seed=9)])


def devices():
    B = K.box; C = K.cyl
    # 吸顶灯 Ø500（原点在顶面中心，往下挂）
    item("D_light", [C("light base", (0, 0, -.012), .2, .024, WHITE, verts=64), C("diffuser", (0, 0, -.045), .25, .045, DIFF, verts=64, bevel=.012)], where=None)
    # 智能开关 86 × 86（原点在贴墙面中心）
    item("D_switch", [B("switch plate", (0, -.0045, 0), (.086, .009, .086), WHITE, .002)]
         + [B("switch key", (x, -.0105, 0), (.026, .004, .07), WHITE, .0015) for x in (-.028, 0, .028)]
         + [B("switch led", (x, -.0128, .028), (.006, .001, .002), LED, 0) for x in (-.028, 0, .028)], where=None)
    # 壁挂空调 900 × 240 × 290
    rr = [(y - .12, z) for y, z in K.rounded_rect(.24, .29, .07)]
    item("D_ac", [K.slab("ac body", rr, -.45, .45, WHITE, axis="X", bevel=.004), B("ac vent", (0, -.205, -.115), (.82, .03, .022), DARK, .002),
                  B("ac louver", (0, -.222, -.128), (.8, .012, .03), WHITE, .002, rot=(.5, 0, 0)), B("ac display", (.3, -.2415, .03), (.07, .002, .022), ACD, 0)], where=None)
    # 55 寸电视 1230 × 710，挂墙
    item("D_tv", [B("tv body", (0, -.03, 0), (1.232, .03, .712), BLACK, .003), B("tv screen", (0, -.0455, 0), (1.21, .002, .69), TVS, 0),
                  B("tv mount", (0, -.008, 0), (.3, .016, .2), BLACK, .002)], where=None)
    # 智能音箱 Ø110 × 170（放在柜子上，原点在底面）
    item("D_speaker", [C("speaker body", (0, 0, .08), .055, .16, TAUPE, verts=48, bevel=.01), C("speaker top", (0, 0, .163), .053, .006, BLACK, verts=48, bevel=.002),
                       K.lathe("speaker ring", [(.165, .04), (.168, .04), (.168, .046), (.165, .046)], RING, segments=48)])
    # 中控屏 120 × 120
    item("D_panel", [B("panel body", (0, -.006, 0), (.12, .012, .12), WHITE, .003), B("panel screen", (0, -.0125, 0), (.104, .002, .104), PANEL, 0)], where=None)
    # 智能门锁 70 × 360（贴在门上）
    item("D_lock", [B("lock body", (0, -.015, 0), (.07, .03, .36), BLACK, .006), B("lock pad", (0, -.031, .09), (.05, .002, .09), PAD, 0),
                    K.tube("lock handle", [(0, -.03, -.06), (0, -.075, -.06), (.13, -.075, -.06)], .011, BLACK)], where=None)
    # 室内摄像头（墙上高位）
    item("D_camera", [C("cam mount", (0, -.006, 0), .03, .012, WHITE, axis="Y", verts=32), C("cam arm", (0, -.03, -.02), .008, .05, WHITE, axis="Y", verts=12),
                      K.blob("cam head", (0, -.07, -.03), (.045, .045, .045), WHITE, sub=2, smooth=True), C("cam lens", (0, -.112, -.03), .016, .008, LENS, axis="Y", verts=32),
                      C("cam led", (0, -.105, .0), .003, .004, LED, axis="Y", verts=12)], where=None)
    # 吸顶 AP Ø180
    item("D_ap", [C("ap body", (0, 0, -.015), .09, .03, WHITE, verts=48, bevel=.006), K.lathe("ap led", [(-.031, .03), (-.031, .034), (-.0315, .034), (-.0315, .03)], LED, segments=48)], where=None)
    # 人体传感器 Ø45
    item("D_motion", [K.blob("motion dome", (0, 0, -.01), (.023, .023, .016), WHITE, sub=2, smooth=True)], where=None)
    # 水浸传感器 Ø50（放地上）
    item("D_leak", [C("leak body", (0, 0, .007), .025, .014, WHITE, verts=32, bevel=.003)])
    # 燃气报警器 Ø90
    item("D_gas", [C("gas body", (0, 0, -.017), .045, .034, WHITE, verts=48, bevel=.005)] + [B("gas slot", (math.cos(a) * .028, math.sin(a) * .028, -.0345), (.012, .003, .001), DARK, 0, rot=(0, 0, a)) for a in [k * math.pi / 6 for k in range(12)]], where=None)
    # 浴霸 300 × 300
    item("D_heater", [B("heater frame", (0, 0, -.01), (.3, .3, .02), WHITE, .003)] + [B("heater grille", (0, y, -.0205), (.22, .006, .001), DARK, 0) for y in (-.1, -.08, .08, .1)]
         + [C("heater lamp", (0, 0, -.021), .055, .004, HEAT, verts=48)], where=None)
    # 智能晾衣架（电机在吊顶，两根杆垂下 0.5 m）
    item("D_rack", [B("rack motor", (0, 0, -.045), (.14, .5, .09), WHITE, .006), B("rack light", (0, -.07, -.091), (.1, .2, .002), DIFF, 0)]
         + [K.tube("rack bar", [(-.6, y, -.55), (.6, y, -.55)], .012, ALU) for y in (-.18, .18)]
         + [C("rack cable", (x, y, -.3), .002, .5, ALU, verts=6) for x in (-.4, .4) for y in (-.18, .18)], where=None)
    # 门窗传感器
    item("D_doorsensor", [B("sensor a", (0, -.006, 0), (.016, .012, .06), WHITE, .002), B("sensor b", (.026, -.006, 0), (.012, .012, .04), WHITE, .002)], where=None)
    # 弱电箱面板 300 × 400
    item("D_box", [B("box panel", (0, -.01, 0), (.3, .02, .4), WHITE, .004)] + [B("box line", (0, -.0205, z), (.26, .001, .003), DARK, 0) for z in (-.12, .12)], where=None)
    # 窗帘电机（装在轨道一端）
    item("D_motor", [C("curtain motor", (0, 0, -.04), .028, .3, WHITE, axis="X", verts=32, bevel=.004)], where=None)


(furniture if PART == "furniture" else devices)()
# 预览时排成一排（导出的 GLB 里每件的位置无所谓，网页里会重新摆）
x = 0.0
gap = .4 if PART == "furniture" else .12
for o in GRID:
    lo, hi = K.bounds([o])
    w = hi.x - lo.x
    o.location.x += x - lo.x
    x += w + gap
K.ground()
rep = K.check()
os.makedirs(OUT, exist_ok=True)
if opts.get("glb"):
    K.export_glb(os.path.join(OUT, f"{PART}.glb"))
if opts.get("preview"):
    K.preview(OUT, PART, views=("hero", "front", "top"), samples=int(opts.get("samples", 32)), res=(1600, 700))
