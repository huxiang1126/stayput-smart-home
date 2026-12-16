# 全屋智能规划演示（Stayput）

走进一套按真实户型图搭出来的家，直接点家里的东西：灯、窗帘、电视、空调、音箱、天气。点家具会量出真实尺寸，并提示这里该留什么插座。

设备是模拟的，没有连接真实设备。

![客厅，回家](预览_1_回家.jpg)

![客厅，夜景](预览_3_夜景.jpg)

## 打开

```bash
python3 -m http.server 18931
```

浏览器访问 http://localhost:18931 。需要联网，three.js 从 jsDelivr 加载。

## 客厅的照片级画面

- 走动时是实时 3D；在「沙发后面」或「电视旁边」站定，画面会换成离线渲染的 360° 全景。
- 每盏灯单独渲成一层，开关灯就是把这些层重新相加，所以照片里的灯也能点。
- 窗帘开、合各一套。电视画面和全息影像仍由网页实时画。
- 目前只有客厅有这一档，其他房间是实时 3D。

## 文件

| 路径 | 内容 |
|---|---|
| `index.html` | 整个演示 |
| `model.json` | 户型数据：墙、门、窗、房间，单位米 |
| `models.json` | 家具和设备模型，由 `models/pack.py` 打包 |
| `photo/` | 全景图层；`photo/m/` 是手机用的小尺寸 |
| `照片级测试/living.py` | Blender 搭客厅并渲染 |
| `照片级测试/all.sh` | 一次渲完四张全景并拆出灯光图层 |

## 重新渲染

需要 Blender 5.2。素材没有放进仓库（约 160 MB），按 `照片级测试/素材/清单.txt` 从 [Poly Haven](https://polyhaven.com) 下载到同名文件夹，然后：

```bash
cd 照片级测试
blender -b --factory-startup -P sky.py
blender -b --factory-startup -P city.py
bash all.sh > all.log 2>&1
python3 finish.py
```

在 Apple M5 上每张约 6 分钟。

## 素材

家具、材质和夜景来自 Poly Haven，CC0 1.0。沙发、窗帘、地毯、盖毯和挂画是自己做的。
