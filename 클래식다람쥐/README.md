# 클래식 다람쥐

클래식 음악을 좋아하는 사람들을 위한 커뮤니티입니다. 작곡가별 토크룸, 큐레이션, 자유 토크룸에서 글과 댓글을 나눕니다.

| 항목 | 내용 |
|---|---|
| 기간 | 2025.08 ~ 2026.03 (내 커밋 기준) |
| 역할 | **프론트엔드** (프론트엔드 2명, 백엔드 2명) |
| 기술 | Next.js 15, React 19, TypeScript, Zustand, Axios, Tailwind CSS |
| 링크 | [classic-daramg 조직](https://github.com/classic-daramg) · [프론트엔드](https://github.com/classic-daramg/client) · [백엔드](https://github.com/classic-daramg/server) |

## 소개

**내가 맡은 일**

- 로그인, 회원가입, 토큰 갱신
- 글쓰기, 마이페이지, 프로필 수정
- 작곡가 토크룸, 자유 토크룸, 큐레이션 화면
- 출시 전 QC와 화면 오류 수정

일부 화면과 로그인 코드는 다른 프론트엔드 팀원과 함께 수정했습니다. 아래에는 내 커밋으로 확인되는 내용을 적었습니다.

## 문제와 해결

### 문제 1. 토큰이 만료되면 여러 요청이 한꺼번에 실패함

**문제**: 한 화면에서 API를 여러 개 호출하는데, 로그인 토큰이 만료되면 모두 401로 실패합니다. 요청마다 토큰을 갱신하면 갱신 요청도 여러 번 나갑니다.

**해결** ([첫 구현](https://github.com/classic-daramg/client/commit/67c3f3f), [현재 코드](https://github.com/classic-daramg/client/blob/main/src/lib/apiClient.ts))

```mermaid
sequenceDiagram
  participant A as 요청 A
  participant B as 요청 B
  participant I as Axios 인터셉터
  participant S as 서버
  A->>S: API 호출
  B->>S: API 호출
  S-->>I: A 401
  I->>S: 토큰 갱신 (한 번만)
  S-->>I: B 401
  Note over I: B는 대기열에서 기다림
  S-->>I: 새 토큰
  I->>S: A, B 다시 요청
```

- 첫 번째 401만 토큰을 갱신하고, 나머지 요청은 대기열에서 기다림
- 갱신이 끝나면 새 토큰으로 모두 다시 요청
- 요청마다 재시도를 한 번으로 제한해 무한 반복 방지

**추가 수정**: 갱신 요청이 백엔드가 요구하는 방식과 맞지 않는 문제가 있어, 리프레시 토큰을 `Authorization` 헤더로 보내도록 맞췄습니다. 새 리프레시 토큰이 오지 않으면 기존 토큰을 유지하도록 했습니다. ([219c5b5](https://github.com/classic-daramg/client/commit/219c5b5))

### 문제 2. 모바일에서 팝업 뒤 화면이 같이 스크롤됨 (UI 개선)

**문제**: 작곡가 검색창을 연 상태에서 스크롤하면 뒤쪽 화면이 움직였습니다. iOS에서는 `overflow: hidden`만으로 막히지 않는 경우가 있습니다.

**해결**: 팝업이 열리면 `body`를 고정하고, 닫으면 원래 스크롤 위치로 돌아가는 공용 훅 [`useBodyScrollLock`](https://github.com/classic-daramg/client/blob/main/src/hooks/useBodyScrollLock.ts)을 만들었습니다. 스크롤바가 사라지면서 화면이 밀리지 않도록 너비도 보정했습니다. ([060523a](https://github.com/classic-daramg/client/commit/060523a))

### 문제 3. 화면마다 작성 시간 처리가 다름 (UI 개선)

**문제**: 글, 댓글, 알림 화면이 시간 표시 코드를 각각 갖고 있었습니다. 서버가 시간대 표시 없이 UTC 시간을 보내면 브라우저가 한국 시간으로 해석해 9시간 차이가 날 수 있었습니다.

**해결**: 시간 처리를 [`dateUtils`](https://github.com/classic-daramg/client/blob/main/src/lib/dateUtils.ts)로 모으고, 시간대 표시가 없으면 UTC로 해석하게 했습니다. 화면 5곳이 같은 함수를 쓰도록 바꿨습니다. ([6df2d27](https://github.com/classic-daramg/client/commit/6df2d27))

## 배운 점

- **인증은 정상 흐름보다 만료 상황이 어렵다.** 여러 요청이 동시에 실패하는 경우까지 생각해야 했습니다.
- **API 약속은 먼저 맞춰야 한다.** 토큰을 어디에 담아 보낼지가 달라 여러 번 수정했습니다. 구현 전에 백엔드와 요청 형식을 확정하는 것이 빨랐을 것입니다.
- **같은 코드가 반복되면 버그도 반복된다.** 시간 처리를 한곳에 모은 뒤에는 고칠 곳도 하나가 됐습니다.
- **다시 한다면** 토큰을 자바스크립트로 읽을 수 없는 HttpOnly 쿠키에 보관하는 방식을 백엔드와 함께 검토하겠습니다.
