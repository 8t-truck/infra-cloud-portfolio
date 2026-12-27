# 문제해결 5. SSH 비밀번호 로그인이 꺼지지 않음 (홈서버)

[← 차곡차곡](../) · [← 문제상황 보기](../문제상황/05-SSH-비밀번호-로그인-차단-실패.md)

상태: **해결**

**확인 과정**

1. `sudo sshd -T | grep -i passwordauthentication`으로 실제 적용값을 확인하니 `yes`였습니다.
2. `sudo grep -ri passwordauthentication /etc/ssh/`로 같은 설정이 있는 파일을 찾았습니다.

**원인**: `/etc/ssh/sshd_config.d/50-cloud-init.conf`의 `yes`가 메인 설정보다 먼저 적용되고 있었습니다.

**조치**

1. 새 창에서 SSH 키로 접속되는지 먼저 확인하고, 기존 접속 창은 닫지 않음
2. 해당 파일의 값도 `no`로 수정
3. `sudo sshd -t`로 문법을 검사하고 SSH 재시작

**결과**: 키 인증을 설정한 뒤 휴대폰 핫스팟에 연결한 PC로 집 밖 네트워크에서도 접속되는 것을 확인했습니다.
