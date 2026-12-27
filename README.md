# 권건우 · 인프라/클라우드 포트폴리오

데이터센터 운영(DCO)·엔지니어와 클라우드·개발 직무를 준비하는 대학교 3학년입니다.
서비스를 만들고, 배포하고, 측정하면서 만난 문제와 해결 과정을 기록합니다.

## 프로젝트

| 프로젝트 | 소개 | 내 역할 | 대표 문제 해결 |
|---|---|---|---|
| **[차곡차곡](./차곡차곡)** | 빌라 이중주차 관리와 빈자리 공유 서비스 | 팀장, 백엔드·배포, 홈서버 | AWS 자동 배포와 실패 시 롤백, [30명 부하테스트](./차곡차곡/부하테스트-1차) |
| **[InfraStruct](./InfraStruct)** | Java 코드로 클라우드 자원을 선언하는 IaC 프레임워크 | 실행 계획·검증 모듈 | 의존성 순서 정렬, 순환 의존성 탐지 |
| **[클래식 다람쥐](./클래식다람쥐)** | 클래식 음악 커뮤니티 | 프론트엔드 | 동시 요청 때의 토큰 갱신, 모바일 UI 개선 |

모든 프로젝트는 같은 폴더 구조를 씁니다.

```
프로젝트/
├── README.md   소개, 내 역할, 문제 목록
├── 문제상황/    무엇이 문제였는지
├── 문제해결/    원인과 조치 (문제상황과 같은 파일 이름)
└── 배운점/
```

## 학습 기록

| 폴더 | 내용 | 상태 |
|---|---|---|
| **[자격증](./자격증)** | 리눅스마스터 2급, AWS SAA, 네트워크 | 준비 예정 |
| **[코딩테스트](./코딩테스트)** | 백준 94문제, 프로그래머스 6문제 | 진행 중 |

## 직무별로 보기

| 관심 직무 | 먼저 볼 내용 |
|---|---|
| 데이터센터 DCO·엔지니어 | [홈랩 운영](./차곡차곡/홈랩-운영), [부하테스트와 병목 분석](./차곡차곡/부하테스트-1차), [배포 장애 해결](./차곡차곡/문제해결/01-AWS-첫-배포-실패.md), [서버 응급실](https://github.com/8t-truck/linux-exercise) |
| 클라우드·개발 | [AWS 배포 구성](./차곡차곡#구조), [InfraStruct](./InfraStruct), [클래식 다람쥐](./클래식다람쥐) |

## GitHub 조직과 저장소

| 조직 | 저장소 |
|---|---|
| [2026-KW-HACKATHON](https://github.com/2026-KW-HACKATHON) | 차곡차곡: [소개](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging) · [백엔드](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend) · [프론트엔드](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-frontend) |
| [InfraTect](https://github.com/InfraTect) | [InfraStruct](https://github.com/InfraTect/InfraStruct) |
| [classic-daramg](https://github.com/classic-daramg) | 클래식 다람쥐: [프론트엔드](https://github.com/classic-daramg/client) · [백엔드](https://github.com/classic-daramg/server) |
| [ApplicationSoftware-Project](https://github.com/ApplicationSoftware-Project) | No More Receipts(영수증 지출 관리, 팀 프로젝트): [백엔드](https://github.com/ApplicationSoftware-Project/AppDevelop) · [데스크톱 앱](https://github.com/ApplicationSoftware-Project/FrontEnd) |
| 개인 | [서버 응급실](https://github.com/8t-truck/linux-exercise): 리눅스 서버 장애 진단 연습 사이트 |

## 기록 원칙

- 실제로 한 것만 쓰고, 아직 안 한 것은 "예정"으로 표시합니다.
- 팀 프로젝트는 내가 맡은 부분을 구분하고 PR이나 커밋을 연결합니다.
- 확인한 사실과 추정을 구분하고, 수치에는 원본 데이터를 함께 둡니다.
- 비밀번호, 개인정보, 서버 접속 정보는 올리지 않습니다.
