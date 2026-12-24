# 맨하탄 라이드

실제 지도, 지형, 건물 데이터로 만든 3D 맨하탄 섬을 자전거, 오토바이, 자동차로 달리는 브라우저 게임입니다. 모델은 Blender로 만들었습니다. 그랜드 센트럴, 플랫아이언, 세인트 패트릭 대성당, 9/11 메모리얼을 비롯한 랜드마크와 명소 80여 곳은 실제 위치와 건물 외곽선, 공개된 치수를 바탕으로 하나씩 따로 만들었습니다.

**플레이: https://wbmaker2.github.io/manhattan-ride/**

![맨하탄 섬 Blender 렌더](blender/preview_midtown.jpg)

## 게임 모드

- 자유 주행: 맨하탄 섬 전체와 다섯 개의 다리(브루클린, 맨해튼, 윌리엄스버그, 퀸스보로, 조지 워싱턴)
- 랜드마크 투어 40곳: 도착하면 해설을 읽거나 음성으로 들을 수 있습니다
- 배달: 번 돈으로 자전거, 저지, 헬멧, 배낭을 꾸밉니다
- 센트럴 파크 타임트라이얼 (9.8 km), 브루클린 브리지 스프린트 (1.7 km): 내 최고 기록의 고스트와 달립니다

날씨 다섯 가지(맑음, 흐림, 비, 안개, 눈)와 자동 날씨, 사계절, 시각을 고를 수 있습니다. 사진 모드와 이어 달리기도 있습니다. 기록, 돈, 설정은 모두 이 기기의 브라우저에만 저장되고 서버로 보내지 않습니다.

## 조작

W 페달(가속), S 브레이크, A와 D 핸들, Shift 전력 질주, B 벨(경적), V 탈것 바꾸기, C 시점, M 지도, O 사진, I 주행 정보, E 전기 자전거, R 도로로 복귀, P 일시정지. 키는 설정에서 바꿀 수 있습니다. 게임패드를 연결하면 바로 쓸 수 있고, 휴대폰에서는 화면의 조이스틱과 버튼을 사용합니다.

개선 내용과 구조는 [PLAN.md](PLAN.md)에 정리했습니다.

## 폴더

- `game/` 게임 (`gh-pages` 브랜치로 배포되는 폴더)
- `blender/` 섬 전체, 랜드마크, 자전거, 오토바이, 자동차와 차량 등의 `.blend` 파일
- `source/` 데이터 변환과 Blender 모델링 스크립트 (경로는 제작 환경 기준이라 다시 실행하려면 수정이 필요합니다). 랜드마크는 `heroes*.py`, 만드는 도구는 `hk.py`, 랜드마크 자리의 일반 건물을 비우는 단계는 `hero_city.py`입니다

## 내 컴퓨터에서 실행

```
cd game
python3 -m http.server 8000
```

http://localhost:8000 을 엽니다. `index.html`을 직접 열면 브라우저 보안 정책 때문에 실행되지 않습니다.

## 출처

지도와 건물: [Overture Maps](https://overturemaps.org), © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (ODbL). 지형: AWS Terrain Tiles. 엔진: [three.js](https://threejs.org) (MIT, `game/lib/THREE-LICENSE.txt`).
