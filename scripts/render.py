"""밤9 TOPick 캐러셀 렌더러.

posts/<폴더>/post.json 을 읽어서 같은 폴더에 slide01.jpg, slide02.jpg ... 를 만든다.
사용법: python scripts/render.py posts/2026-12-03
필요한 것: playwright(크로미움 또는 시스템 크롬), 한글 폰트 Noto Sans CJK KR
"""
import html
import json
import os
import sys

from playwright.sync_api import sync_playwright

W, H = 1080, 1350
BG, INK, MUTED, LINE = "#F5F3EE", "#16161A", "#55555E", "#E2DFD8"
ACCENT, ACCENT_DARK, ACCENT_ON_DARK = "#D9481C", "#B8360F", "#FF8A63"
FONT = "'Noto Sans CJK KR', 'Noto Sans KR', sans-serif"


def esc(s):
    return html.escape(str(s))


def multiline(s):
    return "<br>".join(esc(x) for x in str(s).split("\n"))


def badge(dark=False):
    bg, fg, top = (BG, INK, ACCENT) if dark else (INK, BG, "#FF6A3D")
    return (f'<span style="background:{bg};color:{fg};padding:10px 22px;border-radius:30px">'
            f'밤9 <span style="color:{top}">TOP</span>ick</span>')


def page(inner, dark=False):
    bg, fg = (INK, BG) if dark else (BG, INK)
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{W}px;height:{H}px}}
body{{background:{bg};color:{fg};font-family:{FONT}}}
.root{{width:{W}px;height:{H}px;box-sizing:border-box;padding:88px;display:flex;flex-direction:column;justify-content:space-between}}
.top{{display:flex;justify-content:space-between;align-items:center;font-size:26px;font-weight:700}}
h1,h2,p{{margin:0}}
</style></head><body><div class="root">{inner}</div></body></html>"""


def header(label, dark=False):
    return f'<div class="top">{badge(dark)}<span style="color:{"#C9C7C0" if dark else MUTED}">{esc(label)}</span></div>'


def cover(post, total):
    rows = []
    for i, it in enumerate(post["items"]):
        color = ACCENT if i < 3 else INK
        border = f"border-bottom:1px solid {LINE};" if i < len(post["items"]) - 1 else ""
        rows.append(
            f'<div style="display:flex;align-items:center;gap:28px;padding:20px 0;{border}">'
            f'<span style="font-size:52px;font-weight:900;color:{color};width:44px">{it["rank"]}</span>'
            f'<span style="font-size:40px;font-weight:700;flex-grow:1">{esc(it["short"])}</span>'
            f'<span style="font-size:24px;color:{MUTED}">{esc(it["volume"])}</span></div>')
    inner = (
        header(post["date_label"])
        + '<div style="display:flex;flex-direction:column;gap:20px">'
        f'<div style="font-size:30px;font-weight:700;color:{ACCENT_DARK}">오늘의 인기 검색어 TOP{len(post["items"])}</div>'
        f'<h1 style="font-size:84px;font-weight:900;line-height:1.2;letter-spacing:-2px">오늘 사람들이<br>많이 찾아본 <span style="color:{ACCENT}">{len(post["items"])}가지</span></h1></div>'
        f'<div style="background:#fff;border:2px solid {INK};border-radius:28px;padding:16px 40px;display:flex;flex-direction:column">{"".join(rows)}</div>'
        f'<div style="display:flex;justify-content:space-between;align-items:center;font-size:24px">'
        f'<span style="color:{MUTED}">Google 인기 급상승 기준 · 구글 검색량 대략치</span>'
        f'<span style="font-size:30px;font-weight:900">왜 떴는지 넘겨보기 →</span></div>')
    return page(inner)


def issue(it, idx, total):
    num_color = ACCENT if it["rank"] <= 3 else INK
    srcs = " · ".join(it["sources"])
    if it.get("note"):
        srcs += " · " + it["note"]
    inner = (
        header(f"{idx} / {total}")
        + '<div style="display:flex;flex-direction:column;gap:32px">'
        '<div style="display:flex;align-items:center;gap:24px">'
        f'<span style="font-size:120px;font-weight:900;color:{num_color};line-height:1">{it["rank"]}</span>'
        f'<span style="font-size:26px;font-weight:700;border:2px solid {INK};border-radius:30px;padding:8px 20px">검색어 \'{esc(it["keyword"])}\' · {esc(it["volume"])}</span></div>'
        f'<h2 style="font-size:72px;font-weight:900;line-height:1.2">{multiline(it["title"])}</h2>'
        '<div style="display:flex;flex-direction:column;gap:12px">'
        f'<div style="font-size:26px;font-weight:700;color:{ACCENT_DARK}">왜 떴나</div>'
        f'<p style="font-size:34px;line-height:1.6">{esc(it["why"])}</p></div>'
        f'<div style="background:{INK};color:{BG};border-radius:24px;padding:32px 40px;display:flex;flex-direction:column;gap:12px">'
        f'<div style="font-size:24px;font-weight:700;color:{ACCENT_ON_DARK}">한 줄 정리</div>'
        f'<div style="font-size:36px;font-weight:700;line-height:1.45">{esc(it["oneline"])}</div></div></div>'
        f'<div style="font-size:22px;color:{MUTED}">출처: {esc(srcs)}</div>')
    return page(inner)


def outro(total, handle):
    card = ('<div style="border:1px solid #3A3A42;border-radius:24px;padding:30px 40px;display:flex;gap:32px;align-items:center">'
            '<span style="font-size:40px;font-weight:900;color:#FF8A63;width:110px">{a}</span><span style="font-size:34px">{b}</span></div>')
    inner = (
        header(f"{total} / {total}", dark=True)
        + '<div style="display:flex;flex-direction:column;gap:48px">'
        '<h2 style="font-size:96px;font-weight:900;line-height:1.2">내일 밤 9시에<br><span style="color:#FF6A3D">또 만나요</span></h2>'
        '<div style="display:flex;flex-direction:column;gap:20px">'
        + card.format(a="공유", b="\"오늘 뭐 있었어?\" 묻는 친구에게")
        + card.format(a="팔로우", b="매일 밤 9시, 오늘의 인기 검색어 TOP5")
        + '</div></div>'
        '<div style="display:flex;flex-direction:column;gap:8px;font-size:24px;color:#C9C7C0;line-height:1.5">'
        f'<span style="display:flex;align-items:center;gap:14px;font-size:30px;color:{BG};font-weight:700">'
        f'<span style="background:#FF6A3D;color:{INK};font-weight:900;font-size:24px;padding:4px 12px;border-radius:8px">N9</span>{esc(handle)}</span>'
        '<span>데이터: Google 트렌드 · 이슈마다 서로 다른 출처 3곳 이상 확인</span>'
        '<span>이 게시물은 AI(Claude)가 만들고 사람이 검수했어요.</span></div>')
    return page(inner, dark=True)


def text_slide(s, idx, total):
    dark = s.get("dark", False)
    accent = "#FF6A3D" if dark else ACCENT
    muted = "#C9C7C0" if dark else MUTED
    inner = (
        header(f"{idx} / {total}", dark=dark)
        + '<div style="display:flex;flex-direction:column;gap:40px">'
        + (f'<div style="font-size:30px;font-weight:700;color:{accent}">{esc(s["kicker"])}</div>' if s.get("kicker") else "")
        + f'<h1 style="font-size:{s.get("size", 88)}px;font-weight:900;line-height:1.2;letter-spacing:-2px">{multiline(s["heading"])}</h1>'
        + (f'<p style="font-size:38px;line-height:1.6;color:{muted}">{multiline(s["body"])}</p>' if s.get("body") else "")
        + '</div>'
        + f'<div style="font-size:26px;color:{muted}">{esc(s.get("footer", ""))}</div>')
    return page(inner, dark=dark)


def build_pages(post):
    handle = post.get("handle", "@bam9.topick")
    if post["type"] == "daily":
        total = len(post["items"]) + 2
        pages = [cover(post, total)]
        pages += [issue(it, i + 2, total) for i, it in enumerate(post["items"])]
        pages.append(outro(total, handle))
        return pages
    total = len(post["slides"])
    return [text_slide(s, i + 1, total) for i, s in enumerate(post["slides"])]


def main(folder):
    with open(os.path.join(folder, "post.json"), encoding="utf-8") as f:
        post = json.load(f)
    pages = build_pages(post)
    chrome = os.environ.get("CHROME_PATH")
    with sync_playwright() as p:
        kw = {"args": ["--no-sandbox"]}
        if chrome:
            kw["executable_path"] = chrome
        browser = p.chromium.launch(**kw)
        tab = browser.new_page(viewport={"width": W, "height": H})
        for i, content in enumerate(pages, start=1):
            tab.set_content(content, wait_until="load")
            tab.wait_for_timeout(150)
            out = os.path.join(folder, f"slide{i:02d}.jpg")
            tab.screenshot(path=out, type="jpeg", quality=92)
            print("rendered", out)
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1])
