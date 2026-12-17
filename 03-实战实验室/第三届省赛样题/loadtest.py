#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""并发压测：统计 200 / 503 / 其它，以及 P50 / P95 / P99 延迟。

用法：
  python loadtest.py --url http://localhost:8080/ --concurrency 50 --total 500
  python loadtest.py --url http://<alb-dns>/ --concurrency 20 --total 2000 --id-key
"""
import argparse
import statistics
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid


def one(url, timeout, use_id):
    target = url
    if use_id:
        sep = "&" if "?" in url else "?"
        target = f"{url}{sep}id={uuid.uuid4().hex[:8]}"
    t0 = time.time()
    try:
        with urllib.request.urlopen(target, timeout=timeout) as r:
            r.read()
            return r.status, (time.time() - t0) * 1000
    except urllib.error.HTTPError as e:
        return e.code, (time.time() - t0) * 1000
    except Exception:
        return 0, (time.time() - t0) * 1000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:8080/")
    ap.add_argument("--concurrency", type=int, default=10)
    ap.add_argument("--total", type=int, default=200)
    ap.add_argument("--timeout", type=float, default=10)
    ap.add_argument("--id-key", action="store_true", help="每次带随机 id（不打缓存）")
    args = ap.parse_args()

    results = []
    lock = threading.Lock()
    counter = {"n": 0}

    def worker():
        while True:
            with lock:
                if counter["n"] >= args.total:
                    return
                counter["n"] += 1
            code, ms = one(args.url, args.timeout, args.id_key)
            with lock:
                results.append((code, ms))

    threads = [threading.Thread(target=worker) for _ in range(args.concurrency)]
    t0 = time.time()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = time.time() - t0

    lat = sorted(ms for _, ms in results)
    codes = {}
    for c, _ in results:
        codes[c] = codes.get(c, 0) + 1

    def pct(p):
        if not lat:
            return 0
        idx = min(len(lat) - 1, int(len(lat) * p))
        return lat[idx]

    print(f"url={args.url} concurrency={args.concurrency} total={args.total} elapsed={elapsed:.1f}s")
    print("status:", dict(sorted(codes.items())))
    print(f"latency ms: P50={pct(0.50):.0f} P95={pct(0.95):.0f} P99={pct(0.99):.0f} max={lat[-1] if lat else 0:.0f}")
    if codes.get(200, 0) == 0:
        print("!! 没有任何 200，先查服务是否起来")
        sys.exit(1)


if __name__ == "__main__":
    main()
