"""승인된 게시물을 Instagram API로 캐러셀 게시한다 (GitHub Actions에서 실행).

posts/<폴더>/APPROVED 파일이 있고 published.json이 없는 폴더만 게시한다.
필요한 비밀값(GitHub Secrets): IG_ACCESS_TOKEN, IG_USER_ID
"""
import glob
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://graph.instagram.com/" + os.environ.get("IG_API_VERSION", "v25.0")
TOKEN = os.environ.get("IG_ACCESS_TOKEN", "")
USER_ID = os.environ.get("IG_USER_ID", "")
REPO = os.environ["GITHUB_REPOSITORY"]
SHA = os.environ["GITHUB_SHA"]


def call(method, path, params):
    params = dict(params, access_token=TOKEN)
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    if method == "GET":
        req = urllib.request.Request(url + "?" + data.decode())
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace").replace(TOKEN, "***")
        raise RuntimeError(f"{method} {path} -> HTTP {e.code}: {body}") from None


def wait_ready(container_id):
    for _ in range(30):
        st = call("GET", container_id, {"fields": "status_code"}).get("status_code")
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"container {container_id} status {st}")
        time.sleep(5)
    raise RuntimeError(f"container {container_id} not ready in time")


def publish(folder):
    with open(os.path.join(folder, "post.json"), encoding="utf-8") as f:
        post = json.load(f)
    images = sorted(glob.glob(os.path.join(folder, "slide*.jpg")))
    if not 2 <= len(images) <= 10:
        raise RuntimeError(f"{folder}: 캐러셀은 이미지 2~10장이 필요해요 (지금 {len(images)}장)")
    children = []
    for img in images:
        url = f"https://raw.githubusercontent.com/{REPO}/{SHA}/{img}"
        res = call("POST", f"{USER_ID}/media", {"image_url": url, "is_carousel_item": "true"})
        children.append(res["id"])
        print("item container", res["id"], img)
    for cid in children:
        wait_ready(cid)
    base = {"media_type": "CAROUSEL", "children": ",".join(children), "caption": post["caption"]}
    try:
        carousel = call("POST", f"{USER_ID}/media", dict(base, is_ai_generated="true"))
    except RuntimeError as e:
        if "is_ai_generated" not in str(e):
            raise
        print("is_ai_generated 미지원 응답, AI 표시 없이 다시 시도:", e)
        carousel = call("POST", f"{USER_ID}/media", base)
    wait_ready(carousel["id"])
    done = call("POST", f"{USER_ID}/media_publish", {"creation_id": carousel["id"]})
    info = call("GET", done["id"], {"fields": "permalink,timestamp"})
    result = {"media_id": done["id"], "permalink": info.get("permalink"),
              "timestamp": info.get("timestamp"), "images": len(images)}
    with open(os.path.join(folder, "published.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("PUBLISHED", folder, result.get("permalink"))


def main():
    if not TOKEN or not USER_ID:
        sys.exit("IG_ACCESS_TOKEN 또는 IG_USER_ID 비밀값이 없어요. 저장소 Settings > Secrets에 넣어주세요.")
    only = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else None
    folders = [only] if only else sorted(os.path.dirname(p) for p in glob.glob("posts/*/APPROVED"))
    todo = [f for f in folders if os.path.exists(os.path.join(f, "APPROVED"))
            and not os.path.exists(os.path.join(f, "published.json"))]
    if not todo:
        print("게시할 승인된 게시물이 없어요.")
        return
    for folder in todo:
        publish(folder)


if __name__ == "__main__":
    main()
