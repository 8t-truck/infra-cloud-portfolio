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

## 테스트 주도 개발(TDD)로 검증한 동작

`PlanCreator`와 `Validator`를 개발할 때 기대하는 동작을 테스트로 먼저 작성했습니다. 테스트가 실패하는 것을 확인한 뒤 기능을 구현하고, 코드를 정리한 뒤에도 같은 테스트로 기존 동작이 유지되는지 확인했습니다.

- **실행 순서의 일관성** — 같은 자원 목록을 다른 순서로 입력해도 실행 계획이 같아야 합니다. [PlanCreator 테스트 18개](https://github.com/InfraTect/InfraStruct/pull/25)에는 순환 의존성으로 계획 생성에 실패한 직후에도 정상 입력을 처리할 수 있는지 확인하는 사례를 포함했습니다.
- **검증 오류의 누락 방지** — 한 자원에서 여러 오류가 발생하거나 공통 검증과 프로바이더 검증에서 각각 오류를 발견해도 결과에 모두 남아야 합니다. [Validator와 ValidationResult 테스트 19개](https://github.com/InfraTect/InfraStruct/pull/42)에 이 조건을 포함했습니다.

두 PR에 병합된 **JUnit 5 테스트 37개**를 통해 실행 순서나 검증 규칙을 변경할 때 기존 동작이 깨지는지 확인할 수 있습니다.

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
