# today_stock.ai

Threads 계정 @today_stock.ai 에 국장 빅이슈를 자동으로 올리는 봇. 사용자는 한국어로 소통하고 개발자가 아니므로, 설명은 쉬운 한국어로 하고 명령어는 그대로 실행할 수 있게 준다.

## 구조
- `bot/market.py` 시세 (Yahoo chart API), KRX 휴장일 판단
- `bot/news.py` RSS 헤드라인 (제목·링크만)
- `bot/writer.py` AI 팀: 리서처 → 작가 → (규칙 검사) → 편집장. 반려되면 작가가 최대 `max_attempts`번 다시 씀
- `prompts/researcher.md`, `prompts/writer.md`, `prompts/editor.md` 역할별 지침
- `bot/checks.py` 규칙 검사: 데이터에 없는 숫자, 부호, 금지어, 글자 수
- `bot/card.py` 1080x1350 카드 (상승 빨강, 하락 파랑)
- `bot/threads.py` Threads 공식 API
- **지금 게시 방식 (2026-11-05~):** 사장님 PC의 Claude Code 예약 작업(평일 08:00 장 전, 22:00 밤 미장(오늘 국장 마감 포함), 일요일 22:00 내일 국장 전 체크. 점심·퇴근길 예약은 2026-11-24에 껐다(조회수가 낮아서))이 `POSTING.md` 순서대로 `prepare` → 직접 리서처·작가·편집장 → `finish` → 커밋·푸시 → `publish`. Claude API 크레딧을 안 쓴다.
- `.github/workflows/post.yml` 예전 방식(API 팀). 예약은 꺼져 있고 손으로 실행할 때만 돈다. 둘을 같이 켜면 같은 글이 두 번 올라갈 수 있다.
- `config.toml` 시간대별 종목, 피드, 금지어, 역할별 effort

## 지켜야 할 것
- 종목 추천, 매수·매도 권유, 단정적 예측이 나올 수 있는 변경은 하지 않는다. 금지어와 편집장 기준을 약하게 만들지 않는다.
- 글의 숫자는 시세 데이터에서만 나온다. 모델이 숫자를 계산·생성하게 하지 않는다.
- 기사 본문을 가져오거나 저장하지 않는다 (제목과 링크만).
- `.env`, 토큰, API 키를 읽어서 출력하거나 커밋하지 않는다.
- Claude 모델은 `config.toml`의 `[claude] model` 하나만 쓴다.

## 명령
```bash
.venv\Scripts\python -m bot.main draft --slot afterwork --no-ai --force --out out   # Claude 없이 미리보기
.venv\Scripts\python -m bot.main draft --slot morning --force --out out         # 실제 AI 팀 (ANTHROPIC_API_KEY 필요)
.venv\Scripts\python -m bot.main whoami                                         # Threads 토큰 확인
```
미리보기 결과는 `out/` (git 제외). `drafts/`는 GitHub Actions가 카드 이미지를 공개하려고 커밋하는 곳.

## 개발 역할 에이전트 (.claude/agents)
- `tone-editor` 말투·글 구성 담당. `prompts/*.md`만 고친다.
- `pipeline-dev` 코드·워크플로 담당.
- `qa-reviewer` 검수 담당. 고치지 않고 문제만 보고한다.
