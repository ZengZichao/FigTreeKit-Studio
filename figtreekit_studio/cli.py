"""
cli — 控制台入口

用法:
  figtreekit-studio                    # 原生桌面窗口（默认，不依赖浏览器）
  figtreekit-studio --browser          # 改用系统浏览器打开
  figtreekit-studio --no-window        # 仅启动服务，不打开任何界面
  figtreekit-studio --port 9000
  python -m figtreekit_studio          # 等效
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import shutil
import sys
import tempfile
import threading
import time
import webbrowser
from pathlib import Path


def _ensure_std_streams() -> None:
    """Windows 窗口子系统（console=False）冻结包中 stdout/stderr 为 None。

    `print()` 与核心 CLI 的 `sys.stdout.write()` 在 None 上会抛 AttributeError；
    冻结包的 `--smoke-test` 与回退提示都需要标准流。缺失时重定向到 os.devnull。
    """
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w", encoding="utf-8")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w", encoding="utf-8")


def _smoke_test() -> int:
    """打包自检：起服务 → 健康检查 → POST /api/generate → 校验 PNG。

    仅与本进程刚启动的环回服务（固定 127.0.0.1 + OS 分配的整数端口）通信。
    """
    from figtreekit_studio.server import create_server

    server = create_server("127.0.0.1", 0)
    port = int(server.server_address[1])
    # /api/generate 要求显式工作目录（0.1.1 起的必填项），自检也不例外：
    # 用一个临时目录，顺带证明产物确实落盘。
    work_dir = tempfile.mkdtemp(prefix="ftk_smoke_")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=180)

        # --- 健康检查 ---
        conn.request("GET", "/api/health")
        resp = conn.getresponse()
        health = json.loads(resp.read().decode("utf-8"))
        print(f"[smoke] health: java_ok={health.get('java_ok')} jar_ok={health.get('jar_ok')}")
        if not (health.get("java_ok") and health.get("jar_ok")):
            print("[smoke] environment incomplete")
            return 3

        # --- 生成 ---
        body = json.dumps({
            "tree_text": "((A:0.1,B:0.2):0.3,(C:0.4,D:0.5):0.6);",
            "layout": "rectilinear",
            "work_dir": work_dir,
            "tip_labels": "show",
            "width": 600,
            "height": 400,
        })
        conn.request("POST", "/api/generate", body=body,
                     headers={"Content-Type": "application/json"})
        resp = conn.getresponse()
        d = json.loads(resp.read().decode("utf-8"))
        conn.close()

        if not d.get("ok"):
            print(f"[smoke] generate FAILED: {d.get('error')}")
            return 2
        if not str(d.get("image", "")).startswith("data:image/png;base64,"):
            print("[smoke] image is not PNG data URI")
            return 2
        leftovers = [n for n in Path(work_dir).rglob("*") if n.is_file()]
        if not leftovers:
            print("[smoke] no artefacts written under the working directory")
            return 2
        print(f"[smoke] generate OK, image {len(d['image'])} chars; "
              f"{len(leftovers)} artefact(s) under the session directory")
        print("SMOKE TEST PASSED")
        return 0
    finally:
        server.shutdown()
        server.server_close()
        shutil.rmtree(work_dir, ignore_errors=True)


def main(argv=None):
    _ensure_std_streams()
    ap = argparse.ArgumentParser(
        prog="figtreekit-studio",
        description="FigTreeKit Studio — 可视化调参 + 实时预览 + 可复现脚本导出",
    )
    ap.add_argument("--host", default="127.0.0.1",
                    help="绑定地址 (默认且仅允许 127.0.0.1；非回环需 --allow-remote-bind)")
    ap.add_argument("--allow-remote-bind", action="store_true",
                    help="显式允许绑定到非回环地址（服务无鉴权，请谨慎）")
    ap.add_argument("--port", type=int, default=None,
                    help="端口 (默认: 桌面模式自动选择, 浏览器模式 8777)")
    ap.add_argument("--browser", action="store_true",
                    help="用系统浏览器打开，而非原生桌面窗口")
    ap.add_argument("--no-window", action="store_true",
                    help="仅启动服务，不打开任何界面")
    ap.add_argument("--no-browser", action="store_true",
                    help="(兼容旧参数) 等价于 --no-window")
    ap.add_argument("--smoke-test", action="store_true",
                    help="打包应用自检：在冻结包内跑完整生成链后退出（CI 使用）")
    args = ap.parse_args(argv)

    if args.smoke_test:
        raise SystemExit(_smoke_test())

    headless = args.no_window or args.no_browser

    # --- 仅起服务 ---
    if headless:
        from figtreekit_studio.server import serve
        serve(host=args.host,
             port=args.port if args.port is not None else 8777,
             allow_remote=args.allow_remote_bind)
        return

    # --- 浏览器模式 ---
    if args.browser:
        port = args.port if args.port is not None else 8777
        url = f"http://{args.host}:{port}"

        def _open_browser():
            time.sleep(0.8)
            webbrowser.open(url)
        threading.Thread(target=_open_browser, daemon=True).start()

        from figtreekit_studio.server import serve
        # allow_remote 必须透传：否则 `--browser --host 0.0.0.0 --allow-remote-bind`
        # 会被 serve() 拒绝，而报错信息恰恰在叫用户补上这个他已经补了的参数。
        serve(host=args.host, port=port, allow_remote=args.allow_remote_bind)
        return

    # --- 桌面窗口模式（默认，不依赖浏览器）---
    from figtreekit_studio.desktop import run_desktop

    ok = run_desktop(host=args.host, allow_remote_bind=args.allow_remote_bind, port=args.port)
    if not ok:
        # pywebview 不可用 → 回退浏览器模式
        print("[FigTreeKit Studio] pywebview 不可用，回退到浏览器模式 "
              "(pip install pywebview 可启用原生窗口)")
        port = args.port if args.port is not None else 8777
        url = f"http://{args.host}:{port}"
        threading.Thread(
            target=lambda: (time.sleep(0.8), webbrowser.open(url)), daemon=True
        ).start()
        from figtreekit_studio.server import serve
        # 与上面的 --browser 分支同理：allow_remote 必须透传，否则
        # 「pywebview 不可用 + 用户显式给了 --allow-remote-bind」会被 serve 拒绝。
        serve(host=args.host, port=port, allow_remote=args.allow_remote_bind)


if __name__ == "__main__":
    main()
