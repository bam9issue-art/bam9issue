# 밤9 TOPick

매일 밤 9시, 오늘 사람들이 PICK한 TOPIC 5를 정리하는 인스타그램 계정(@bam9.topick)의 자동 게시 저장소예요.

## 흐름
1. Claude가 그날 게시물을 만들어 `posts/<날짜>/`에 올려요 (`post.json`, `slide01.jpg` ...).
2. 사람이 확인하고 승인하면 Claude가 그 폴더에 `APPROVED` 파일을 추가해요.
3. GitHub Actions(`Instagram 게시`)가 승인된 폴더만 Instagram API로 캐러셀 게시하고, 결과를 `published.json`에 남겨요.
   - `published.json`이 있는 폴더는 다시 올리지 않아요 (중복 게시 방지).

## 비밀값 (Settings > Secrets and variables > Actions)
| 이름 | 내용 |
|---|---|
| `IG_ACCESS_TOKEN` | Meta 앱에서 발급한 Instagram 장기 액세스 토큰 (약 60일마다 갱신) |
| `IG_USER_ID` | Instagram user_id 숫자 (`토큰 확인` 실행 결과에 나와요) |

토큰은 채팅이나 파일에 붙여넣지 말고 이곳에만 넣으세요.

## 확인용
- Actions > `토큰 확인 (게시 안 함)` > Run workflow: 토큰이 맞는 계정에 연결됐는지만 확인해요.

## 직접 실행 (Claude 작업 환경)
```
python3 scripts/render.py posts/<폴더>     # post.json → slide01.jpg ...
```
