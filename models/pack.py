"""把 furniture.glb、devices.glb 打包成 models.json（网页发布用）。用法：python3 models/pack.py"""
import base64, json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
json.dump({k: base64.b64encode((root / f"{k}.glb").read_bytes()).decode() for k in ("furniture", "devices", "living")}, open(root / "models.json", "w"))
