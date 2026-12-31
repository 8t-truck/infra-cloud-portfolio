# 문제 해결

[← InfraStruct](../) · [문제 상황](../문제상황/) · [배운 점](../배운점/)

## 1. 검증 오류를 모아서 반환하기

[PR #42 · Validator 구현](https://github.com/InfraTect/InfraStruct/pull/42) · 병합 완료

검증 중 발견한 문제 하나를 `Violation`으로 표현했다. 오류 코드, 자원의 논리 ID, 필드명, 메시지를 담아 호출자가 오류의 종류와 수정 위치를 확인할 수 있게 했다. 여러 건의 오류는 `ValidationResult`에 모았다.

공통 검증은 논리 ID 누락·중복, 필수 필드 이름, 순환 참조 등을 확인한다. 공통 검증에서 위반이 발견돼도 프로바이더별 검증을 이어서 수행하고 두 결과를 합친다.

순환 참조는 깊이 우선 탐색(DFS)으로 찾았다. 현재 탐색 경로에 있는 자원을 다시 만나면 순환 구간을 추출해 오류 메시지에 담았다. 예를 들어 `A → B → C → A`라면 선언을 작성한 사람이 세 자원의 참조 관계를 따라가며 원인을 확인할 수 있다.

## 2. 의존성에 따라 실행 계획 만들기

[PR #25 · PlanCreator 구현](https://github.com/InfraTect/InfraStruct/pull/25) · 병합 완료

| 단계 | 구현 방식 |
|---|---|
| 변경 사항 분류 | 논리 ID 중복을 검사하고 생성·수정 그룹과 삭제 그룹을 분리했다. |
| 그래프 구성 | 생성·수정은 원하는 상태의 의존성을 사용했다. 삭제는 현재 상태의 의존성을 읽고 간선 방향을 뒤집었다. |
| 실행 순서 결정 | 진입 차수가 0인 자원을 우선순위 큐에 넣고 논리 ID 순으로 하나씩 꺼냈다. 선행 조건이 충족된 자원은 즉시 같은 큐에 추가했다. |
| 순환 검사 | 위상 정렬 결과에 모든 대상이 포함되지 않으면 실행 계획 생성을 중단했다. |

생성·수정 계획 뒤에 삭제 계획을 붙였다. 계산에 사용하는 상태는 호출마다 새로 만들어 이전 호출이 실패해도 다음 계획에 영향을 주지 않도록 했다.

내부 실행 순서를 만드는 `createPlan()`과 사람이 검토할 변경 내역을 출력하는 `renderExternalPlan()`을 분리했다. 검토 화면에서는 작업 유형별로 변경을 모아 볼 수 있다.

## 3. 필수 문자열의 공백 검증 추가

[PR #58 · 필수 필드 값 검사](https://github.com/InfraTect/InfraStruct/pull/58) · **병합 대기**

필수 문자열이 비어 있거나 공백뿐이면 `EMPTY_REQUIRED_VALUE`와 해당 필드명을 반환하도록 구현했다. 선택 필드, 숫자 0, 불리언 false 등은 빈 문자열로 오인하지 않는지 확인했다.

단위 테스트 7개와 통합 테스트 2개를 추가했다. 통합 테스트에서는 실제 예제 클래스를 `Scanner → DesiredStateCreator → Validator` 순서로 처리해 정상적인 VPC 참조는 통과하고 빈 CIDR 문자열에서는 오류가 한 건 발생하는지 검사했다.

## 병합된 테스트 37개

| 테스트 클래스 | 추가한 테스트 메서드 | 주요 검증 사례 |
|---|---:|---|
| [PlanCreatorTest](https://github.com/InfraTect/InfraStruct/blob/dev/framework/src/test/java/com/infrastruct/internal/PlanCreatorTest.java) | 18 | 역순 삭제, 동순위 처리, 순환 거부, 실패 후 재호출 |
| [ValidatorTest](https://github.com/InfraTect/InfraStruct/blob/dev/framework/src/test/java/com/infrastruct/spi/ValidatorTest.java) | 16 | 중복 ID, 자기 참조, 분리된 그래프의 순환, 복수 오류 보존 |
| [ValidationResultTest](https://github.com/InfraTect/InfraStruct/blob/dev/framework/src/test/java/com/infrastruct/spi/ValidationResultTest.java) | 3 | 검증 결과 객체의 동작 |

PR #25와 #42의 병합 시점에 추가한 테스트 메서드를 집계했다. PR #58의 9개는 제외했다.

[다음 글에서 설계하며 배운 점 보기 →](../배운점/)
