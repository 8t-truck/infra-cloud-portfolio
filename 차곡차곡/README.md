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

### 문제 1. 첫 AWS 배포가 세 번 막힘

**문제**: 로컬에서는 검증을 마쳤지만, 실제 AWS에 처음 배포할 때 이미지를 ECR에 올리는 과정이 세 단계에서 차례로 실패했습니다.

**원인과 해결**

| 오류 | 원인 | 해결 |
|---|---|---|
| `Not authorized to perform sts:AssumeRoleWithWebIdentity` | GitHub가 보내는 OIDC `sub` 값에 조직·저장소 ID가 붙어 있어 신뢰 정책과 달랐음 | GitHub API로 실제 접두어를 확인해 신뢰 정책 수정 |
| `The repository with name '...' does not exist` | ECR 저장소 이름이 GitHub 변수와 다름 | 저장소, 변수, 권한 정책의 이름을 통일 |
| `not authorized to perform: ecr:GetDownloadUrlForLayer` | push 때 기존 레이어를 확인하는 권한이 빠짐 | 필요한 권한만 추가 |

**결과**: 배포 후 헬스체크 200과 DB 조회를 확인했습니다. 같은 오류를 다시 겪지 않도록 오류 메시지와 조치를 배포 문서에 남겼습니다. ([#45](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/45))

### 문제 2. 배포가 실패하면 서비스가 멈출 수 있음

**문제**: 자동 배포는 잘못된 버전도 자동으로 올립니다. 새 버전이 뜨지 않으면 서비스가 그대로 멈춥니다.

**해결**: 배포 스크립트를 다음 순서로 만들었습니다. ([deploy.sh](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/blob/dev/deploy/deploy.sh))

1. 이미지를 `latest`가 아닌 커밋 해시로 구분해 어떤 버전인지 추적
2. DB 마이그레이션이 실패하면 기존 컨테이너를 건드리지 않고 중단
3. 재시작 후 약 30초 동안 `/health` 확인
4. 실패하면 이전 이미지로 되돌리고 배포를 실패로 표시

**결과**: EC2와 같은 구조를 로컬에 만들어 첫 배포, 재배포, 깨진 이미지의 롤백을 확인했습니다. DB 마이그레이션은 자동으로 되돌리지 않으므로 이전 코드와 호환되게 작성해야 합니다. ([#44](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/44))

### 문제 3. 같은 칸의 예약이 겹칠 수 있음

**문제**: 관리인이 겹치는 시간대의 요청을 동시에 수락하면 한 칸에 두 대가 배정될 수 있습니다. 코드에서 먼저 조회해 확인하는 것만으로는 그 사이에 들어온 요청을 막지 못합니다.

**해결**: 두 단계로 막았습니다. ([#26](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/26))

- 수락할 때 요청 행을 잠가(`SELECT ... FOR UPDATE`) 같은 요청을 두 번 처리하지 않게 함
- PostgreSQL `EXCLUDE` 제약으로 같은 칸에서 수락된 시간대가 겹치면 DB가 거부

**결과**: DB가 거부한 요청은 원인을 알 수 있는 409 오류로 안내합니다. 토큰 이동과 알림도 같은 트랜잭션에서 처리해, 일부만 반영되는 일이 없습니다.

### 문제 4. 동시 사용자 30명에서 느려짐 (원인 분석까지 완료)

**문제**: 30명이 동시에 쓰면 화면 로딩 p95가 0.5초에서 4.0초로 늘었습니다. 서버 오류(5xx)는 없었습니다.

**분석**: API 컨테이너가 평균적으로 코어 하나를 다 썼습니다. API 서버의 워커가 1개라 CPU가 유력한 병목입니다.

**다음 단계**: 워커를 늘리고 같은 조건으로 다시 측정해 추정이 맞는지 확인할 예정입니다. → [1차 보고서](./부하테스트-1차)

## 배운 점

- **배포는 권한과 이름이 맞아야 끝난다.** 로컬에서 성공해도 클라우드 권한 문제는 실제 환경에서만 드러났습니다. 오류 메시지가 가리키는 단계부터 하나씩 좁히는 방법을 익혔습니다.
- **실패를 전제로 만들어야 한다.** 배포 성공보다 실패했을 때 돌아갈 방법을 먼저 정하는 것이 중요했습니다.
- **데이터 규칙은 DB에서도 지켜야 한다.** 동시 요청은 애플리케이션 코드의 확인만으로 막을 수 없습니다.
- **동작하는 것과 빠른 것은 다르다.** 오류가 0건이어도 사용자는 4초를 기다릴 수 있다는 것을 측정하고 나서 알았습니다.
