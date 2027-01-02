# 홈랩 운영

[← 차곡차곡](../)

약 15년 된 노트북에 Ubuntu Server를 설치해 홈서버로 쓰고 있습니다. 2026년 10월에 구축했습니다.

## 서버 사양

| 항목 | 사양 |
|---|---|
| 기종 | 삼성 노트북 (x86-64, 약 15년 사용) |
| CPU | AMD 쿼드코어 최대 1.4GHz (4코어 4스레드) |
| RAM | 4GB (OS에서 쓸 수 있는 용량 약 3GB) |
| 디스크 | 삼성 mSATA SSD 128GB (MZMTD128) |
| GPU | 별도 GPU 없음 (CPU 내장 그래픽) |
| OS | Ubuntu Server 26.04 LTS |

CPU·디스크는 2026-12-31 `lscpu`, `lsblk`, `free`로 확인했습니다.

## 네트워크

| 항목 | 구성 |
|---|---|
| 공유기 | ipTIME AX1500SR |
| 서버 연결 | 구축 당시 Wi-Fi. |
| 내부 IP | 공유기 DHCP 예약으로 고정 |
| 외부 접속 | 포트포워딩을 통한 SSH |
| 서비스 공개 | Cloudflare Tunnel (서비스용 포트는 열지 않음) |

```mermaid
flowchart LR
  out[외부 PC] -->|SSH 키 인증| router[공유기<br>ipTIME AX1500SR]
  mac[맥북] --> router
  router -->|포트포워딩| server[홈서버<br>Ubuntu Server 26.04]
```

## 접속 보안

- ed25519 키로만 SSH 접속을 허용하고 비밀번호 로그인은 차단
- 외부 포트는 기본 22번이 아닌 다른 번호를 사용

공인 IP, 내부 IP, 포트 번호, 계정 이름은 공개하지 않습니다.

## 외부 공개

`chagokparking.com`으로 들어온 요청을 Cloudflare Tunnel로 받아 차곡차곡의 웹과 API를 제공합니다. 구조와 시험 결과: [홈서버 외부 공개](./외부-공개)

## 모니터링

서버 상태를 항상 기록하고 맥북에서 SSH 터널로 실시간 대시보드를 봅니다. 자세한 내용: [홈서버 상시 모니터링](./모니터링)

| 항목 | 내용 |
|---|---|
| 수집 | 자원 5초, 건강 항목 30초, SSD SMART 10분 간격. 14일 보관 |
| 건강 항목 | 온도, 전원·배터리, 디스크, API 헬스체크, 인터넷 연결, 컨테이너 상태, 실패한 서비스, SSH 공격 시도(fail2ban), SSD 수명 |
| 실행 | systemd 사용자 서비스 (Python 표준 라이브러리만 사용, 메모리 31MB) |
| 접속 | 서버 안(127.0.0.1)에서만 열림. 밖에서는 SSH 터널 |

<img src="./모니터링/images/dashboard-health.png" width="720" alt="홈서버 모니터 대시보드의 서버 건강 영역">
