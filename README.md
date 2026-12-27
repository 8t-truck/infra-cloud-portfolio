# 권건우 · 인프라/클라우드 포트폴리오

직접 운영하고, 측정하고, 고친 과정을 기록하는 저장소입니다.
데이터센터 운영(DCO)·엔지니어와 클라우드·개발 직무를 함께 준비하고 있는 대학교 3학년입니다.

## 대표 기록

### [차곡차곡 부하테스트 1차](./performance/01-chagok-load-test)

주차 관리 웹 서비스에 실제 브라우저로 1 → 5 → 15 → 30명을 동시에 접속시켜 한계를 측정했습니다.

- 30명까지 5xx 오류 0건. 다만 화면 로딩 p95가 0.5초에서 **4.0초**로 늘었습니다.
- 사용자를 15명에서 30명으로 2배 늘렸을 때 처리량은 1.6배만 늘었습니다.
- 유력한 병목은 **워커 1개로 도는 API 서버의 CPU**입니다. 2차 테스트에서 검증할 예정입니다.

## 구성

| 폴더 | 내용 | 상태 |
|---|---|---|
| [performance](./performance) | 부하테스트와 병목 분석 | 1건 |
| [homelab](./homelab) | 홈서버 구성, 운영, 장애 대응 보고서 | 정리 예정 |
| [ui-improvements](./ui-improvements) | UI 개선 전후 비교 | 정리 예정 |
| [certifications](./certifications) | 리눅스마스터 2급, AWS SAA, 네트워크 | 준비 중 |
| [coding-test](./coding-test) | 알고리즘 문제 풀이 | 기존 저장소 연결 |

## 직무별로 보기

| 관심 직무 | 먼저 볼 곳 |
|---|---|
| 데이터센터 DCO·엔지니어 | [homelab](./homelab), [서버 응급실](https://github.com/8t-truck/linux-exercise), [certifications](./certifications) |
| 클라우드·개발 | [performance](./performance), [ui-improvements](./ui-improvements), [coding-test](./coding-test) |

## 다른 프로젝트

- [서버 응급실 (linux-exercise)](https://github.com/8t-truck/linux-exercise): 리눅스 서버 장애 진단을 연습하는 학습 사이트. HTML/CSS/JavaScript, nginx 배포 설정 포함

## 기록 원칙

1. 실제로 한 것만 씁니다. 아직 안 한 것은 "예정"으로 표시합니다.
2. 수치에는 원본 데이터를 함께 둡니다.
3. 확인한 사실과 추정을 구분합니다.
4. 비밀번호, 개인정보, 공인 IP와 내부 접속 정보는 올리지 않습니다.
