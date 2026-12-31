# 홈서버 상시 모니터링

[← 홈랩 운영](../)

홈서버의 상태를 5초~10분 간격으로 계속 기록하고, 맥북에서 SSH 터널로 실시간 대시보드를 봅니다. 2026-12-31에 구축했습니다.

원래는 [부하테스트 1차](../../부하테스트-1차) 때 테스트하는 동안만 켜던 성능 측정 도구였습니다. 이것을 항상 돌아가는 서비스로 바꾸고, 홈서버 운영에 필요한 건강 항목(온도, 전원, 디스크, SSD 수명, 보안 로그 등)을 추가했습니다. 요구사항은 제가 정했고, 구현과 측정은 AI(Claude Code)가 수행했습니다.

## 화면

![서버 상태, 온도·전원·디스크·API·인터넷·SSH 공격·SSD 타일과 그래프, 컨테이너 표](./images/dashboard-health.png)

맨 위 상태 표시는 아래 [판정 기준](#판정-기준)에 따라 정상·주의·위험으로 바뀝니다. 캡처 시점에는 부팅 때 실패한 systemd 서비스(`systemd-networkd-wait-online`) 1개가 남아 있어 "주의"였습니다. SSH 공격 IP의 뒤 두 자리는 캡처할 때 가렸습니다.

<details>
<summary>다크 모드</summary>

![다크 모드 대시보드](./images/dashboard-health-dark.png)

</details>

같은 대시보드의 "서비스 성능" 영역입니다. 아래 화면은 12월 24일 [부하테스트 1차](../../부하테스트-1차)의 기록을 새 대시보드로 연 것입니다.

![서버·컨테이너 CPU, 응답 시간, 화면 로딩, DB 연결 그래프와 병목 후보, 느린 화면·API·쿼리 표](./images/dashboard-perftest.png)

## 구조

```mermaid
flowchart LR
  subgraph 홈서버
    direction LR
    proc[/proc, cgroup<br>hwmon, 배터리/] --> mon
    docker[Docker<br>web·api·db] -->|접근 로그, inspect| mon
    pg[(PostgreSQL)] -->|pg_stat_activity| mon
    logs[/fail2ban 로그<br>smartd 기록/] --> mon
    mon[monitor.py<br>systemd 사용자 서비스] --> db[(SQLite<br>14일 보관)]
    db --> http[대시보드<br>127.0.0.1:9099]
  end
  mac[맥북 브라우저] -->|SSH 터널| http
```

- **수집기 하나, 파일 하나**: Python 표준 라이브러리만 쓰는 `monitor.py` 한 프로세스가 수집 스레드 3개와 HTTP 서버를 함께 돌립니다. 설치할 패키지가 없습니다.
- **외부에 열지 않음**: 대시보드는 `127.0.0.1`에만 열려 있어서, 밖에서는 SSH 터널로만 볼 수 있습니다. SSH는 키 인증만 허용하고 fail2ban이 지킵니다.
- **sudo 없이 동작**: 모든 값을 일반 사용자 권한으로 읽습니다. SMART처럼 root가 필요한 값은 root 데몬이 남긴 기록 파일을 읽습니다.

## 수집 항목

| 주기 | 항목 | 읽는 곳 |
|---|---|---|
| 5초 | 서버 CPU(전체·가장 바쁜 코어·iowait), RAM, 스왑, 부하, 네트워크, 디스크 쓰기 | `/proc/stat`, `/proc/meminfo`, `/proc/net/dev`, `/proc/diskstats` |
| 5초 | 컨테이너별 CPU·메모리 | cgroup v2 (`cpu.stat`, `memory.current`) |
| 5초 | DB 연결 수, 실행 중 쿼리, 잠금 대기, 200ms 넘게 실행 중인 쿼리 | `pg_stat_activity` (psql 연결 하나를 계속 재사용) |
| 요청마다 | API 경로별 응답 시간·상태 코드 | nginx 접근 로그(JSON)를 `docker logs -f`로 읽음 |
| 30초 | CPU·GPU·보드 온도 | `/sys/class/hwmon` |
| 30초 | 전원 어댑터 연결, 배터리 잔량·상태 | `/sys/class/power_supply` |
| 30초 | 디스크 사용률·남은 용량 | `statvfs` (`df`와 같은 계산) |
| 30초 | API 헬스체크 (nginx → FastAPI `/health`) | HTTP 요청 |
| 30초 | 인터넷 연결 시간 | 1.1.1.1:443 TCP 연결 (실패하면 8.8.8.8:53) |
| 30초 | 가동 시간, 실패한 systemd 서비스 수 | `/proc/uptime`, `systemctl --failed` |
| 30초 | 컨테이너 상태·헬스체크·재시작 횟수 | `docker inspect` |
| 30초 | SSH 접속 시도(Found)·차단(Ban), IP별 횟수 | `/var/log/fail2ban.log` 이어 읽기 |
| 10분 | SSD 사용 시간, 남은 수명, 불량 블록, CRC 오류, 온도 | smartd가 30분마다 남기는 속성 기록 파일 |
| 10분 | 배터리 수명(설계 용량 대비), 충전 횟수 | `/sys/class/power_supply` |

노트북을 서버로 쓰고 있어서 배터리와 어댑터를 따로 봅니다. 어댑터가 빠지면 정전이나 케이블 문제로 판단할 수 있고, 배터리가 사실상 UPS 역할을 하기 때문입니다.

## 판정 기준

| 등급 | 조건 |
|---|---|
| 위험 | API `/health` 응답 없음 · chagok 컨테이너 멈춤 · 컨테이너 헬스체크 실패 · 인터넷 끊김 · CPU 80°C 이상 · 디스크 90% 이상 · 어댑터 분리 중 배터리 30% 미만 · 건강 기록이 90초 넘게 멈춤 |
| 주의 | CPU 70°C 이상 · 디스크 80% 이상 · 어댑터 분리 · RAM 90% 이상 · 실패한 systemd 서비스 · 컨테이너 재시작 · SSD 불량 블록 · SSD 남은 수명 10% 이하 |

기준값은 처음 정한 값이고, 운영하면서 조정할 예정입니다. 성능 쪽은 기존처럼 측정값으로 병목 후보를 표시합니다(API 컨테이너 CPU 포화, DB 커넥션 풀 고갈, 느린 API·화면 등).

## 설계에서 고른 것

| 고민 | 선택 | 이유 |
|---|---|---|
| Prometheus + Grafana, Netdata | 직접 만든 수집기 | RAM이 3GB라서 상시로 수백 MB를 쓰는 도구는 부담. 이미 부하테스트용 수집기가 있었음 |
| 대시보드를 인터넷에 공개 | `127.0.0.1` + SSH 터널 | 서버 정보와 공격 IP가 보이는 화면이라 공개하지 않음. 인증을 새로 만들 필요도 없음 |
| 웹 측정 설정 | 상시 설정과 테스트용 설정을 분리 | 접근 로그는 항상 켜고, 화면 로딩 측정 스크립트는 성능 테스트 중에만 넣음. 평소 사용자 화면은 그대로 |
| 웹 컨테이너가 다시 만들어질 때 | 수집기가 다시 넣음 | 로그 스트림이 끊기면 재연결하면서 설정이 있는지 확인하고 없으면 다시 넣음 |
| 자기 요청 섞임 | 헬스체크에 `?src=perfmon`을 붙여 제외 | 30초마다 보내는 헬스체크가 API 통계에 섞이지 않게 함 |
| 기록 보관 | 14일, 1시간마다 정리 | SQLite `auto_vacuum=incremental`로 지운 만큼 파일도 줄어듦 |
| 긴 범위 조회 | 구간 집계를 SQL에서 처리 | 7일 범위를 Python으로 전부 읽으면 느려서, SQL `group by`로 구간 평균을 냄 |
| 성능 테스트 기록 | 테스트 구간만 별도 파일로 복사 | `./perfmon stop`이 구간을 `runs/`로 복사하고 엑셀 보고서를 만듦. 14일이 지나도 남음 |

## 측정한 비용

2026-12-31에 측정했습니다.

| 항목 | 값 | 측정 방법 |
|---|---|---|
| 수집기 CPU | 1코어의 0.33% | 60초 동안 `/proc/<pid>/stat`의 CPU 시간 차이 |
| 수집기 메모리 | 31MB | `VmRSS` |
| 기록 크기 | 하루 약 6MB, 14일 약 90MB | 하루치 행을 같은 스키마에 넣어 계산(API 요청 수에 따라 늘어남) |
| 대시보드 응답 | 1시간 42ms, 24시간 0.5초, 7일 3.6초 | 7일치 모의 데이터로 집계 함수 시간 측정 |

7일 범위가 느린 것은 CPU가 1.4GHz라서, 5초 단위 원본을 매번 집계하기 때문입니다. 1분 단위 요약 테이블을 따로 두면 줄일 수 있습니다(예정). 1시간이 넘는 범위는 30초마다만 새로고침합니다.

## 첫날 확인한 것

2026-12-31 수집을 시작하고 확인한 값입니다.

| 항목 | 값 | 의미 |
|---|---|---|
| SSH 접속 시도 | 24시간에 377회, fail2ban 차단 2회 | 한 IP가 183회 시도. 서버가 공개키 인증만 받는 것을 확인했으므로(`Permission denied (publickey)`) 비밀번호 대입으로는 로그인할 수 없음 |
| 배터리 수명 | 설계 용량의 47%, 충전 195회 | 정전 때 버틸 수 있는 시간이 새 배터리의 절반 이하일 것으로 추정 |
| SSD | 남은 수명 89%, 3,196시간 사용, 불량 블록 0 | 삼성 mSATA 128GB |
| CPU 온도 | 52~55°C (평상시) | 경고 기준 70°C까지 여유 있음 |
| 실패한 서비스 | `systemd-networkd-wait-online` 1개 | 부팅 때 네트워크 대기 시간 초과. 동작에는 영향 없어 보이며 원인은 확인 예정 |
| 디스크 | 11.2% 사용, 97.6GB 남음 | |

## 만난 문제

- [systemd 서비스에서 docker 권한 거부](../../문제상황/systemd%20서비스%20docker%20권한%20거부/문제상황.md): 터미널에서는 되던 `docker` 명령이 서비스 안에서만 거부됨. 사용자 systemd가 docker 그룹 추가 전부터 떠 있었던 것이 원인
- **linger 꺼짐**: 사용자 서비스는 linger가 꺼져 있으면 로그아웃할 때 멈출 수 있습니다. `loginctl enable-linger`로 켰습니다.
- **SMART는 root 권한 필요**: `smartctl`은 sudo가 필요해서, root로 도는 smartd가 30분마다 남기는 기록 파일(`/var/lib/smartmontools/attrlog.*.csv`)을 읽도록 했습니다.

## 사용법

```bash
# 상시 수집기
systemctl --user status perfmon
systemctl --user restart perfmon

# 맥북에서 대시보드 보기
ssh -p <SSH포트> -L 9099:localhost:9099 <계정>@<서버>
# 브라우저에서 http://localhost:9099

# 성능 테스트 구간 기록
./perfmon start 2차      # 화면 측정 스크립트를 넣고 구간 시작
./perfmon stop           # 측정 제거, 구간 복사, 엑셀 보고서 생성
```

## 한계

- **알림이 없습니다.** 문제가 생겨도 대시보드를 열어야 압니다. 상태가 바뀔 때만 디스코드로 보내는 알림을 추가할 예정입니다.
- 수집기와 대시보드가 같은 프로세스라서, 서버나 수집기가 통째로 죽으면 알 수 없습니다. 서버 밖에서 감시하는 장치가 없습니다.
- 디스크는 `/` 하나만 봅니다. 서버에 디스크가 하나뿐이라서입니다.
- fail2ban 로그가 교체(logrotate)될 때 교체 직전의 몇 줄은 놓칠 수 있습니다.
- 화면 로딩 시간은 성능 테스트 중에 브라우저로 접속한 경우만 잡힙니다.
- 판정 기준값은 아직 운영 데이터로 검증하지 않았습니다.

## 파일

| 파일 | 내용 |
|---|---|
| [code/monitor.py](./code/monitor.py) | 수집기, 집계, 대시보드 서버 |
| [code/dashboard.html](./code/dashboard.html) | 대시보드 (외부 라이브러리 없이 SVG로 그래프) |
| [code/perfmon](./code/perfmon) | 성능 테스트 구간 시작·종료 스크립트 |
| [code/perfmon.service](./code/perfmon.service) | systemd 사용자 서비스 |
| [code/report.py](./code/report.py), [code/xl.py](./code/xl.py) | 테스트 구간 엑셀 보고서 (openpyxl) |
| [code/inject/](./code/inject) | 웹 컨테이너에 넣는 nginx 설정, 화면 로딩 측정 스크립트 |

`report.py`에 필요한 openpyxl과 테스트 계정 파일(`accounts.json`)은 올리지 않았습니다.
