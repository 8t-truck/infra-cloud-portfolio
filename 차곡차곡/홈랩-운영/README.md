# 홈랩 운영

[← 차곡차곡](../)

약 15년 된 노트북에 Ubuntu Server를 설치해 홈서버로 쓰고 있습니다. 2026년 10월에 구축했습니다.

## 서버 사양

| 항목 | 사양 |
|---|---|
| 기종 | 삼성 노트북 (x86-64, 약 15년 사용) |
| CPU | (작성 예정) |
| RAM | 4GB |
| 디스크 | (작성 예정) |
| GPU | 없음 |
| OS | Ubuntu Server 26.04 LTS |

<!-- 빈칸은 홈서버에서 아래 명령으로 확인해 채운다
lscpu | grep -E 'Model name|^CPU\(s\)|Thread|Core'
lsblk -d -o NAME,SIZE,ROTA,MODEL    (ROTA 1 = HDD, 0 = SSD)
free -h
-->

## 네트워크

| 항목 | 구성 |
|---|---|
| 공유기 | ipTIME AX1500SR |
| 서버 연결 | 구축 당시 Wi-Fi. 이후 유선 연결을 시도하며 [문제 확인 중](../문제상황/06-홈서버-유선-연결-시-맥북-인터넷-끊김.md) |
| 내부 IP | 공유기 DHCP 예약으로 고정 |
| 외부 접속 | 포트포워딩을 통한 SSH |

```mermaid
flowchart LR
  out[외부 PC] -->|SSH 키 인증| router[공유기<br>ipTIME AX1500SR]
  mac[맥북] --> router
  router -->|포트포워딩| server[홈서버<br>Ubuntu Server 26.04]
```

## 접속 보안

- ed25519 키로만 SSH 접속을 허용하고 비밀번호 로그인은 차단 ([설정이 적용되지 않았던 문제](../문제해결/05-SSH-비밀번호-로그인-차단-실패.md))
- 외부 포트는 기본 22번이 아닌 다른 번호를 사용

공인 IP, 내부 IP, 포트 번호, 계정 이름은 공개하지 않습니다.
