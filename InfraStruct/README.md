# InfraStruct

Java 코드로 클라우드 자원을 선언하면 변경 계획을 만들어 적용하는 IaC(Infrastructure as Code) 프레임워크입니다. Terraform처럼 코어와 클라우드별 프로바이더를 분리하는 구조를 목표로 팀에서 개발하고 있습니다.

| 항목 | 내용 |
|---|---|
| 기간 | 2026.08 ~ 진행 중 |
| 역할 | **실행 계획(`PlanCreator`)과 검증(`Validator`) 모듈** (팀 4명) |
| 기술 | Java 21, Gradle, JUnit 5, AssertJ, Spotless, Checkstyle, SpotBugs, GitHub Actions |
| 링크 | [InfraTect 조직](https://github.com/InfraTect) · [InfraStruct 저장소](https://github.com/InfraTect/InfraStruct) (개발 코드는 [`dev` 브랜치](https://github.com/InfraTect/InfraStruct/tree/dev)) |

> 아직 개발 중입니다. 각 모듈을 만들고 테스트하는 단계이며, 실제 클라우드에 자원을 만드는 전체 흐름은 완성되지 않았습니다.

## 소개

서버 하나를 만들려면 네트워크와 서브넷이 먼저 있어야 하고, 지울 때는 반대 순서여야 합니다. InfraStruct는 원하는 상태와 현재 상태를 비교해 무엇을 어떤 순서로 바꿀지 계산합니다.

```mermaid
flowchart LR
  A[자원 스캔] --> B[원하는 상태 생성] --> C[검증<br>Validator] --> D[현재 상태와 비교] --> E[실행 계획<br>PlanCreator] --> F[적용]
  style C fill:#dbeafe,stroke:#2563eb,color:#111
  style E fill:#dbeafe,stroke:#2563eb,color:#111
```

파란색이 내가 맡은 모듈입니다.

## 문제와 해결

| # | 문제 | 문제상황 | 문제해결 | 상태 |
|---:|---|---|---|---|
| 1 | 자원을 만들고 지우는 순서를 정해야 함 | [문제상황](./문제상황/01-자원-생성-삭제-순서.md) | [문제해결](./문제해결/01-자원-생성-삭제-순서.md) | 해결 |
| 2 | 오류를 하나씩만 알려 주면 고치기 불편함 | [문제상황](./문제상황/02-오류를-하나씩만-알려-줌.md) | [문제해결](./문제해결/02-오류를-하나씩만-알려-줌.md) | 해결 |
| 3 | `dev` 브랜치의 CI가 계속 실패함 | [문제상황](./문제상황/03-dev-브랜치-CI-실패.md) | [문제해결](./문제해결/03-dev-브랜치-CI-실패.md) | 수정 완료, 리뷰 대기 중 |
| 4 | 필수 값이 비어 있어도 검증을 통과함 | [문제상황](./문제상황/04-빈-필수-값-통과.md) | [문제해결](./문제해결/04-빈-필수-값-통과.md) | 수정 완료, 리뷰 대기 중 |

- [배운 점](./배운점)
