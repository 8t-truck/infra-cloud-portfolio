# 차곡차곡

빌라의 이중주차 문제를 줄이고 남는 주차 칸을 이웃과 나누는 서비스입니다. 2026 KW 해커톤에서 4명이 만들었습니다.

| 항목 | 내용 |
|---|---|
| 기간 | 2026.09 ~ 2026.10 개발, 2026.12 부하테스트, 2027.01 홈서버로 외부 공개 |
| 역할 | **팀장, 백엔드·배포** (팀 4명) |
| 기술 | Python 3.12, FastAPI, SQLAlchemy 2, PostgreSQL 16 + PostGIS, Docker, nginx, AWS(EC2·ECR·RDS), GitHub Actions |
| 링크 | [홈서버 운영 주소(준비 중)](https://chagokparking.com) · [서비스 체험](https://32wolgye-debugging-frontend.vercel.app) · [API 문서](https://2026-kw-hackathon.github.io/32_Wolgye-debugging-backend/) · [프로젝트 소개](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging) · [백엔드](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend) · [프론트엔드](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-frontend) |

<img src="./images/intro.png" width="280" alt="빌라 주차 칸을 입체 배치도로 보여 주는 차곡차곡 소개 화면">

## 소개

좁은 빌라 주차장은 앞차가 빠져야 뒤차가 나올 수 있습니다. 누가 언제 나가는지 알 수 없어서 이른 아침에 전화로 차를 빼 달라고 하는 일이 반복됩니다. 차곡차곡은 출차 시간을 미리 공유해 막힘을 줄이고, 비는 칸은 이웃 빌라와 나누게 합니다.

**내가 맡은 일**

- AWS 배포와 CI/CD 구성 ([#44](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/44), [#45](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/45), [#46](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/46))
- DB 스키마 마이그레이션, 에러 형식 같은 백엔드 공통 기반, 인증 ([#18](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/18), [#21](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/21))
- 공유 주차 요청·승인, 관리자 대시보드, 미등록 차량 제보 API ([#26](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/26), [#27](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/27), [#20](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/20), [#55](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/55))
- 프론트엔드의 빌라별 주차 배치도 ([#57](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-frontend/pull/57), [#58](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-frontend/pull/58))
- 부하테스트 ([1차 보고서](./부하테스트-1차))
- 홈서버 구축과 운영 ([홈랩 운영](./홈랩-운영), [상시 모니터링](./홈랩-운영/모니터링), [외부 공개](./홈랩-운영/외부-공개))

## 구조

```mermaid
flowchart LR
  dev[main 머지] --> ci[GitHub Actions<br>테스트·린트]
  ci --> build[이미지 빌드]
  build -->|OIDC 인증| ecr[(ECR)]
  ecr --> api
  user[사용자] --> nginx
  subgraph EC2
    nginx --> api[FastAPI]
  end
  api --> rds[(RDS<br>PostgreSQL)]
```

2026년 10월 배포 기준입니다. 2027년 1월부터는 홈서버에서 운영을 준비하고 있습니다. 구성: [홈서버 외부 공개](./홈랩-운영/외부-공개)

## 기록

- [문제상황](./문제상황)
- [문제해결](./문제해결)
- [배운점](./배운점)
- [홈랩 운영](./홈랩-운영): 홈서버 사양과 네트워크 구성
- [홈서버 상시 모니터링](./홈랩-운영/모니터링): 서버 건강·성능 실시간 대시보드
- [홈서버 외부 공개](./홈랩-운영/외부-공개): 도메인, Cloudflare Tunnel, 웹·API 배포
- [부하테스트 1차](./부하테스트-1차): 보고서, 원본 데이터, 스크립트

## 관련 PR·커밋

- [chagok-backend PR #11](https://github.com/Team-chagok/chagok-backend/pull/11): 홈서버 배포 구성과 백업
- [32_Wolgye-debugging-backend PR #45](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/45)
- [deploy.sh](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/blob/dev/deploy/deploy.sh)
- [32_Wolgye-debugging-backend PR #44](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/44)
- [32_Wolgye-debugging-backend PR #26](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/26)
