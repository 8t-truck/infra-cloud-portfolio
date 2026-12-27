# 차곡차곡

빌라의 이중주차 문제를 줄이고 남는 주차 칸을 이웃과 나누는 서비스입니다. 2026 KW 해커톤에서 4명이 만들었습니다.

| 항목 | 내용 |
|---|---|
| 기간 | 2026.09 ~ 2026.10 개발, 2026.12 부하테스트 |
| 역할 | **팀장, 백엔드·배포** (팀 4명) |
| 기술 | Python 3.12, FastAPI, SQLAlchemy 2, PostgreSQL 16 + PostGIS, Docker, nginx, AWS(EC2·ECR·RDS), GitHub Actions |
| 링크 | [서비스 체험](https://32wolgye-debugging-frontend.vercel.app) · [API 문서](https://2026-kw-hackathon.github.io/32_Wolgye-debugging-backend/) · [프로젝트 소개](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging) · [백엔드](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend) · [프론트엔드](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-frontend) |

<img src="./images/intro.png" width="280" alt="빌라 주차 칸을 입체 배치도로 보여 주는 차곡차곡 소개 화면">

## 소개

좁은 빌라 주차장은 앞차가 빠져야 뒤차가 나올 수 있습니다. 누가 언제 나가는지 알 수 없어서 이른 아침에 전화로 차를 빼 달라고 하는 일이 반복됩니다. 차곡차곡은 출차 시간을 미리 공유해 막힘을 줄이고, 비는 칸은 이웃 빌라와 나누게 합니다.

**내가 맡은 일**

- AWS 배포와 CI/CD 구성 ([#44](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/44), [#45](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/45), [#46](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/46))
- DB 스키마 마이그레이션, 에러 형식 같은 백엔드 공통 기반, 인증 ([#18](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/18), [#21](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/21))
- 공유 주차 요청·승인, 관리자 대시보드, 미등록 차량 제보 API ([#26](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/26), [#27](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/27), [#20](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/20), [#55](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/55))
- 프론트엔드의 빌라별 주차 배치도 ([#57](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-frontend/pull/57), [#58](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-frontend/pull/58))
- 부하테스트 ([1차 보고서](./부하테스트-1차))
- 홈서버 구축과 운영 ([홈랩 운영](./홈랩-운영))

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

2026년 10월 배포 기준입니다.

## 문제와 해결

| # | 문제 | 문제상황 | 문제해결 | 상태 |
|---:|---|---|---|---|
| 1 | 첫 AWS 배포가 세 번 막힘 | [문제상황](./문제상황/01-AWS-첫-배포-실패.md) | [문제해결](./문제해결/01-AWS-첫-배포-실패.md) | 작성 예정 |
| 2 | 배포가 실패하면 서비스가 멈출 수 있음 | [문제상황](./문제상황/02-배포-실패-시-서비스-중단.md) | [문제해결](./문제해결/02-배포-실패-시-서비스-중단.md) | 작성 예정 |
| 3 | 같은 칸의 예약이 겹칠 수 있음 | [문제상황](./문제상황/03-예약-시간-겹침.md) | [문제해결](./문제해결/03-예약-시간-겹침.md) | 작성 예정 |
| 4 | 동시 사용자 30명에서 느려짐 | [문제상황](./문제상황/04-동시-사용자-30명-성능-저하.md) | [문제해결](./문제해결/04-동시-사용자-30명-성능-저하.md) | 작성 예정 |
| 5 | SSH 비밀번호 로그인이 꺼지지 않음 (홈서버) | [문제상황](./문제상황/05-SSH-비밀번호-로그인-차단-실패.md) | [문제해결](./문제해결/05-SSH-비밀번호-로그인-차단-실패.md) | 작성 예정 |
| 6 | 홈서버를 유선으로 연결하면 맥북 인터넷이 끊김 | [문제상황](./문제상황/06-홈서버-유선-연결-시-맥북-인터넷-끊김.md) | [문제해결](./문제해결/06-홈서버-유선-연결-시-맥북-인터넷-끊김.md) | 작성 예정 |

- [배운 점](./배운점)
- [홈랩 운영](./홈랩-운영): 홈서버 사양과 네트워크 구성
- [부하테스트 1차](./부하테스트-1차): 보고서, 원본 데이터, 스크립트
