# 맨하탄 라이드

실제 지도, 지형, 건물 데이터로 만든 3D 맨하탄 섬을 자전거로 달리는 브라우저 게임입니다. 모델은 Blender로 만들었습니다.

**플레이: https://wbmaker2.github.io/manhattan-ride/**

![맨하탄 섬 Blender 렌더](blender/preview_midtown.jpg)

## 게임 모드

- 자유 주행
- 랜드마크 투어 21곳
- 자전거 배달
- 센트럴 파크 타임트라이얼 (9.8km)

## 조작

W 페달, S 브레이크, A와 D 핸들, Shift 전력 질주, B 벨, C 시점, M 지도, E 전기 자전거, R 도로로 복귀. 휴대폰에서는 화면 버튼을 사용합니다.

## 폴더

- `game/` 게임 (`gh-pages` 브랜치로 배포되는 폴더)
- `blender/` 섬 전체, 랜드마크, 자전거와 차량 등의 `.blend` 파일
- `source/` 데이터 변환과 Blender 모델링 스크립트 (경로는 제작 환경 기준이라 다시 실행하려면 수정이 필요합니다)

## 내 컴퓨터에서 실행

```
cd game
python3 -m http.server 8000
```

http://localhost:8000 을 엽니다. `index.html`을 직접 열면 브라우저 보안 정책 때문에 실행되지 않습니다.

## 출처

지도와 건물: [Overture Maps](https://overturemaps.org), © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (ODbL). 지형: AWS Terrain Tiles. 엔진: [three.js](https://threejs.org) (MIT, `game/lib/THREE-LICENSE.txt`).
