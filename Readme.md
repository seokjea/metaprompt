## 파이썬 테트리스 실행 방법

### 요구 사항
- Python 3.9+

### 설치 및 실행 (Windows / macOS / Linux)
```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -U pip
pip install -r requirements.txt
python tetris.py
```

### 조작키
- 좌/우 화살표: 좌/우 이동
- 아래 화살표: 소프트 드롭
- Space: 하드 드롭
- Z: 반시계 회전
- X / 위 화살표: 시계 회전
- P: 일시정지/재개
- R: 재시작
- Esc: 종료

### 특징
- 10x20 보드, 7개 테트로미노, 다음 큐, 고스트 피스, 홀드, 스코어/레벨, 라인 클리어



