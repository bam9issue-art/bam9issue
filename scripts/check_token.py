"""토큰이 제대로 들어갔는지 확인만 한다 (게시하지 않음)."""
import json
import os
import sys
import urllib.error
import urllib.request

API = "https://graph.instagram.com/" + os.environ.get("IG_API_VERSION", "v25.0")
TOKEN = os.environ.get("IG_ACCESS_TOKEN", "")
USER_ID = os.environ.get("IG_USER_ID", "")

if not TOKEN:
    sys.exit("IG_ACCESS_TOKEN 비밀값이 없어요.")
try:
    url = f"{API}/me?fields=user_id,username,account_type&access_token={TOKEN}"
    with urllib.request.urlopen(url, timeout=30) as r:
        me = json.load(r)
except urllib.error.HTTPError as e:
    sys.exit("토큰 확인 실패: HTTP %s %s" % (e.code, e.read().decode(errors="replace").replace(TOKEN, "***")))

print("연결된 계정:", me.get("username"), "/ 유형:", me.get("account_type"))
print("Instagram user_id:", me.get("user_id"))
if not USER_ID:
    print("IG_USER_ID 비밀값이 아직 없어요. 위 user_id 숫자를 IG_USER_ID로 저장하세요.")
elif str(me.get("user_id")) != USER_ID.strip():
    sys.exit("IG_USER_ID 비밀값이 토큰의 계정과 달라요. 위 user_id 숫자로 바꿔주세요.")
else:
    print("IG_USER_ID 일치. 게시 준비 완료.")
