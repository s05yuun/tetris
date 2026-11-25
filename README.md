# 테트리스 SPA

Python 3.12, uv, FastAPI 기반 한국어 싱글 페이지 테트리스입니다. 화면 새로고침 없이 게임이 진행되며, 키보드와 모바일 터치 버튼을 지원합니다.

## 실행

```bash
cd /home/kilroy/prj/tetris
uv sync --python 3.12
uv run --python 3.12 tetris
```

브라우저에서 http://127.0.0.1:8000 을 엽니다. 서버를 직접 실행하려면 `uv run --python 3.12 uvicorn tetris.app:app --host 127.0.0.1 --port 8000`을 사용하세요.

## 플레이

- ←/→ 이동, ↑ 시계 방향 회전, Z 반시계 회전
- ↓ 한 칸 내리기, Space 즉시 내리기, C 보관 블록
- P 또는 Esc 일시정지, R 다시 시작
- 화면의 낙하 속도 선택에서 쉬움/보통/어려움을 선택할 수 있습니다. 레벨이 오를 때마다 속도가 추가로 빨라집니다.

최고 점수와 난이도 설정은 브라우저에 저장됩니다.

## 테스트

```bash
uv run --python 3.12 pytest -q
```
