#!/usr/bin/env python3
"""把使用者的 Firebase Web App 設定寫入 YRES Teacher Wall 專案。

用法：
    python3 scripts/configure.py --config firebase-config.json [--project-dir .]

firebase-config.json 內容為 Firebase Console 取得的 firebaseConfig，例如：
{
  "apiKey": "...",
  "authDomain": "my-project.firebaseapp.com",
  "projectId": "my-project",
  "storageBucket": "my-project.firebasestorage.app",
  "messagingSenderId": "1234567890",
  "appId": "1:1234567890:web:abcdef"
}
也接受包在 {"firebaseConfig": {...}} 裡的格式。
"""
import argparse
import json
import sys
from pathlib import Path

REQUIRED = ["apiKey", "authDomain", "projectId", "storageBucket", "messagingSenderId", "appId"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, help="firebaseConfig JSON 檔路徑")
    ap.add_argument("--project-dir", default=".", help="teacher-wall 專案目錄（預設目前目錄）")
    args = ap.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    if "firebaseConfig" in cfg:
        cfg = cfg["firebaseConfig"]
    missing = [k for k in REQUIRED if not cfg.get(k) or str(cfg[k]).startswith("YOUR_")]
    if missing:
        sys.exit(f"設定不完整，缺少或仍是佔位符：{', '.join(missing)}")

    root = Path(args.project_dir)
    if not (root / "public" / "index.html").exists():
        sys.exit(f"{root} 看起來不是 teacher-wall 專案目錄（找不到 public/index.html）")

    lines = ",\n".join(f'  {k}: {json.dumps(cfg[k])}' for k in REQUIRED)
    (root / "public" / "firebase-config.js").write_text(
        "// Firebase Web App 設定（由 configure.py 寫入）\n"
        f"window.FIREBASE_CONFIG = {{\n{lines}\n}};\n",
        encoding="utf-8",
    )
    (root / ".firebaserc").write_text(
        json.dumps({"projects": {"default": cfg["projectId"]}}) + "\n", encoding="utf-8"
    )
    print(f"完成：專案 {cfg['projectId']} 的設定已寫入 public/firebase-config.js 與 .firebaserc")
    print("下一步：firebase login 後執行 firebase deploy --only hosting,firestore")
    print(f"部署後網址：https://{cfg['projectId']}.web.app")


if __name__ == "__main__":
    main()
