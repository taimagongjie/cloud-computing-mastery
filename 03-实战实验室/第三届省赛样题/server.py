#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GameDay 样题 Server 复刻（训练用，非官方）

行为对齐官方技术细节：
  1) 最多同时处理 max_concurrent 个 HTTP 请求（默认 5）
  2) 超过并发进入排队；队列积压超过 queue_limit 返回 503
  3) MySQL 缓存重复请求（命中加分），表 test.RdsKillsTest(id, value)
  4) 日志写 log_dir（AWS 上指向 EFS 挂载点）

用法：
  python server.py --config config.yaml
环境变量可覆盖配置：GD_PORT / GD_DB_HOST / GD_LOG_DIR ...
"""
import argparse
import hashlib
import json
import logging
import os
import queue
import sys
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

try:
    import yaml
except ImportError:  # 允许无 pyyaml 时用 JSON 配置
    yaml = None

try:
    import pymysql
except ImportError:
    pymysql = None

CFG = {}
SEM = None
PENDING = 0
PENDING_LOCK = threading.Lock()
LOG_LOCK = threading.Lock()
LOGGER = logging.getLogger("gd")


def load_config(path):
    with open(path, encoding="utf-8") as f:
        if path.endswith((".yaml", ".yml")):
            if yaml is None:
                raise RuntimeError("需要 pyyaml：pip install pyyaml")
            cfg = yaml.safe_load(f)
        else:
            cfg = json.load(f)
    # 环境变量覆盖
    env_map = {
        "GD_PORT": ("server", "port", int),
        "GD_MAX_CONCURRENT": ("server", "max_concurrent", int),
        "GD_QUEUE_LIMIT": ("server", "queue_limit", int),
        "GD_DB_HOST": ("db", "host", str),
        "GD_DB_USER": ("db", "user", str),
        "GD_DB_PASSWORD": ("db", "password", str),
        "GD_DB_NAME": ("db", "database", str),
        "GD_LOG_DIR": ("server", "log_dir", str),
        "GD_WORK_MS": ("server", "work_ms", int),
    }
    for env, (sec, key, cast) in env_map.items():
        if env in os.environ:
            cfg.setdefault(sec, {})[key] = cast(os.environ[env])
    return cfg


def setup_logging(log_dir):
    os.makedirs(log_dir, exist_ok=True)
    LOGGER.setLevel(logging.INFO)
    LOGGER.handlers.clear()
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    fh = logging.FileHandler(os.path.join(log_dir, "app.log"), encoding="utf-8")
    fh.setFormatter(fmt)
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    LOGGER.addHandler(fh)
    LOGGER.addHandler(sh)


def db_conn():
    d = CFG.get("db", {})
    if not pymysql or not d.get("host"):
        return None
    try:
        return pymysql.connect(
            host=d["host"],
            port=int(d.get("port", 3306)),
            user=d.get("user", "admin"),
            password=d.get("password", ""),
            database=d.get("database", "test"),
            connect_timeout=2,
            read_timeout=3,
            write_timeout=3,
            autocommit=True,
        )
    except Exception as e:
        LOGGER.warning("db_connect_failed %s", e)
        return None


def compute_value(key):
    """模拟业务计算：故意耗时 work_ms，让缓存命中可被观测。"""
    time.sleep(CFG.get("server", {}).get("work_ms", 50) / 1000.0)
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def get_or_compute(key):
    """命中数据库返回 (value, True)，否则计算并写回 (value, False)。"""
    conn = db_conn()
    if conn is None:
        return compute_value(key), False, "db_down"
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT value FROM RdsKillsTest WHERE id=%s", (key,))
            row = cur.fetchone()
            if row and row[0] is not None:
                return row[0], True, "hit"
            val = compute_value(key)
            cur.execute(
                "INSERT INTO RdsKillsTest(id, value) VALUES(%s, %s) "
                "ON DUPLICATE KEY UPDATE value=VALUES(value)",
                (key, val),
            )
            return val, False, "miss"
    except Exception as e:
        LOGGER.warning("db_query_failed %s", e)
        return compute_value(key), False, "db_error"
    finally:
        try:
            conn.close()
        except Exception:
            pass


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "GameDayLab/1.0"

    def log_message(self, fmt, *args):  # 关掉默认 stderr 日志
        return

    def _send(self, code, body, extra=None):
        data = body if isinstance(body, bytes) else str(body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        global PENDING
        rid = uuid.uuid4().hex[:8]
        t0 = time.time()
        parsed = urlparse(self.path)

        # 健康检查不占并发额度，避免探针把服务打死
        if parsed.path == "/health":
            self._send(200, json.dumps({"status": "ok"}))
            return

        # 先尝试拿并发令牌
        acquired = SEM.acquire(blocking=False)
        if not acquired:
            with PENDING_LOCK:
                PENDING += 1
                pending_now = PENDING
            if pending_now > CFG["server"].get("queue_limit", 20):
                with PENDING_LOCK:
                    PENDING -= 1
                LOGGER.info("%s 503 queue_full pending=%d", rid, pending_now)
                self._send(503, json.dumps({"error": "queue full"}), {"X-Request-Id": rid})
                return
            acquired = SEM.acquire(timeout=CFG["server"].get("queue_wait_seconds", 2))
            with PENDING_LOCK:
                PENDING -= 1
            if not acquired:
                LOGGER.info("%s 503 wait_timeout", rid)
                self._send(503, json.dumps({"error": "busy"}), {"X-Request-Id": rid})
                return

        try:
            qs = parse_qs(parsed.query)
            key = (qs.get("id") or [parsed.path])[0]
            val, hit, why = get_or_compute(key)
            body = json.dumps({"id": key, "value": val, "cache": why, "request_id": rid})
            dur = (time.time() - t0) * 1000
            LOGGER.info("%s 200 key=%s hit=%d why=%s %.1fms", rid, key, int(hit), why, dur)
            self._send(200, body, {"X-Cache": "HIT" if hit else "MISS", "X-Request-Id": rid})
        except Exception as e:
            LOGGER.exception("%s 500 %s", rid, e)
            self._send(500, json.dumps({"error": "internal"}), {"X-Request-Id": rid})
        finally:
            SEM.release()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=os.path.join(os.path.dirname(__file__), "config.yaml"))
    ap.add_argument("--port", type=int)
    args = ap.parse_args()

    global CFG, SEM
    CFG = load_config(args.config)
    if args.port:
        CFG["server"]["port"] = args.port
    setup_logging(CFG["server"].get("log_dir", "./logs"))
    SEM = threading.BoundedSemaphore(CFG["server"].get("max_concurrent", 5))

    port = CFG["server"].get("port", 8080)
    srv = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    srv.daemon_threads = True
    LOGGER.info("listening on :%d max_concurrent=%d queue_limit=%d",
                port, CFG["server"].get("max_concurrent", 5),
                CFG["server"].get("queue_limit", 20))
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        LOGGER.info("shutdown")


if __name__ == "__main__":
    main()
