# 뉴로의 뇌 게임 (PWA v2)

뇌 지도 탐험 + TIS 타겟 챌린지 + 아티팩트 헌터 + 이 논문 믿을 수 있나?를 하나로 묶은 설치형 웹앱입니다. 외부 서버나 라이브러리 없이 정적 파일만으로 동작합니다.

## 파일 구성

| 파일 | 역할 |
|---|---|
| `index.html` | 시작 화면 (게임 고르기, 별 진행률, 설치 버튼) — GitHub Pages 규칙상 이름 고정 |
| `brain_map_v2.html` | 1편 뇌 지도 탐험 (공유 랭킹 → 이 기기 "내 기록"으로 대체) |
| `tis_challenge_v2.html` | 2편 TIS 타겟 챌린지 (계산 모델·미션 기준 원본 그대로) |
| `artifact_hunter_v2.html` | 3편 아티팩트 헌터 (TIS 중 EEG Δf 아티팩트 신호 체인 퍼즐, 미션 8개) |
| `paper_judge_v2.html` | 4편 이 논문 믿을 수 있나? (가상 논문 8편 심사, 결함 12종 도감) |
| `manifest_v2.webmanifest` | 앱 이름·아이콘·바로가기 |
| `sw_v2.js` | 서비스 워커 (오프라인 캐시) |
| `pwa_v2.js` | 서비스 워커 등록, 새 버전 알림 |
| `assets/fonts/` | Jua·Gowun Dodum (OFL), 앱에 쓰인 글자 조각만 46개 (약 790 KB) |
| `assets/icons/` | 192·512·maskable 512·Apple 180 아이콘 |

저장 키는 원본과 같습니다 (`brainmap_save_v3`, `tis_challenge_v2`, `artifact_hunter_v2`, `paper_judge_v2`). 단, 저장소는 도메인별이라 claude.ai 아티팩트에서 쌓은 기록은 넘어오지 않습니다.

## GitHub Pages 배포

1. GitHub에서 **New repository** → 이름 예: `neuro-games` → **Public** → Create.
2. 저장소 화면에서 **Add file → Upload files** → 이 폴더 안의 파일과 `assets` 폴더를 통째로 끌어다 놓기 → **Commit changes**.
   (폴더 자체가 아니라 *내용물*을 올려야 `index.html`이 저장소 맨 위에 옵니다.)
3. **Settings → Pages** → Source: **Deploy from a branch** → Branch: `main` / `/ (root)` → **Save**.
4. 1~2분 뒤 주소가 표시됩니다: `https://<아이디>.github.io/neuro-games/`

명령줄로 할 때:
```bash
cd neuro_games_pwa_v2
git init && git add . && git commit -m "뉴로의 뇌 게임 PWA v2"
git branch -M main
git remote add origin https://github.com/<아이디>/neuro-games.git
git push -u origin main
```

## 설치

- **Android Chrome / PC Chrome·Edge**: 시작 화면의 "지금 설치하기" 버튼 또는 주소창 오른쪽 설치 아이콘
- **iPhone·iPad**: Safari로 열기 → 공유 버튼 → "홈 화면에 추가" (Safari에서만 가능)
- 한 번 열고 나면 비행기 모드에서도 실행됩니다.

## 수정 후 다시 배포할 때

파일을 고쳤으면 `sw_v2.js` 2번째 줄의 VERSION 끝 글자를 아무거나 바꾼 뒤 올리세요 (예: `...-3419b1bd` → `...-3419b1be`). 글꼴까지 다시 만들 때는 `build_v2.py`를 씁니다. 이미 설치한 사람에게 "새 버전이 있어요 → 업데이트" 알림이 뜹니다.
VERSION이 그대로면 설치된 앱이 예전 글꼴·아이콘 캐시를 계속 쓸 수 있습니다.

## iOS 제약

- 홈 화면 앱은 Safari와 저장소가 분리됩니다 (Safari에서 쌓은 기록이 앱으로 안 넘어감).
- 오래 안 쓰면 iOS가 저장 데이터를 지울 수 있습니다.
- 소리는 첫 터치 뒤에만 나고, 무음 스위치가 켜져 있으면 안 들릴 수 있습니다.
