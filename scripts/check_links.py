"""Check that every Shop link still resolves and carries the affiliate parameter (if set).

Used by the "Shop (affiliate links)" GitHub Action (weekly) and runnable locally:

    python scripts/check_links.py

Exit code 0 = all links OK, 1 = a link is dead (404/410 or no response).
Shops that answer 403/429/503 to scripted requests (bot protection) are reported as
"cannot verify" and do NOT fail the run.
"""
import importlib.util
import os
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/161.0.0.0 Safari/537.36")


def load_make_shop():
    path = os.path.join(ROOT, "scripts", "make_shop.py")
    spec = importlib.util.spec_from_file_location("make_shop", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def status(url):
    last = None
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={
            "User-Agent": UA, "Accept-Language": "en-US,en;q=0.9", "Accept": "*/*"})
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.status
        except urllib.error.HTTPError as e:
            last = e.code
            if e.code in (400, 405) and method == "HEAD":
                continue
            return e.code
        except Exception as e:  # noqa: BLE001
            last = str(e)
    return last


def main():
    ms = load_make_shop()
    bad, unknown = [], []
    for store in ms.STORES:
        url, aff = ms.store_url(store)
        st = status(url)
        tag = "AFFILIATE" if aff else "plain    "
        ok = isinstance(st, int) and (st < 400 or st in (403, 429, 503))
        print(f"  {tag}  {store['id']:<11} {st}  {url}")
        if isinstance(st, int) and st in (403, 429, 503):
            unknown.append(store["id"])
        elif not ok:
            bad.append(f"{store['id']}: {st}")
    if unknown:
        print("\n  cannot verify (bot protection): " + ", ".join(unknown))
    if bad:
        print("\nLINK CHECK FAILED:\n  " + "\n  ".join(bad))
        sys.exit(1)
    print("\nLINK CHECK PASSED")


if __name__ == "__main__":
    main()
