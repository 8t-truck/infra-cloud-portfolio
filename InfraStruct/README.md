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

## 기록

- [문제상황](./문제상황)
- [문제해결](./문제해결)
- [배운점](./배운점)

## 관련 PR·커밋

- [InfraStruct PR #25](https://github.com/InfraTect/InfraStruct/pull/25)
- [InfraStruct 이슈 #23](https://github.com/InfraTect/InfraStruct/issues/23)
- [InfraStruct PR #42](https://github.com/InfraTect/InfraStruct/pull/42)
- [InfraStruct PR #53](https://github.com/InfraTect/InfraStruct/pull/53)
- [InfraStruct PR #58](https://github.com/InfraTect/InfraStruct/pull/58)
- [InfraStruct 이슈 #54](https://github.com/InfraTect/InfraStruct/issues/54)
