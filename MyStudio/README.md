# MyStudio

C/C++ 코딩테스트를 위한 macOS용 IDE입니다. 코드 작성부터 GCC 빌드, 예제 테스트, 풀이 업로드까지 한 화면에서 합니다. 이 포트폴리오의 [코딩테스트](../코딩테스트) 풀이도 이 프로그램으로 올립니다.

| 항목 | 내용 |
|---|---|
| 기간 | 2026.12 ~ 진행 중 |
| 역할 | **개인 프로젝트** (기능 기획과 디자인 방향 결정, 코드는 AI 코딩 도구 Claude Code로 작성) |
| 기술 | Electron, TypeScript, Monaco Editor, xterm.js, clangd(LSP), lldb-dap(DAP), Objective-C++, C |
| 링크 | [MyStudio 저장소](https://github.com/8t-truck/MyStudio) |

<img src="./images/screenshot.png" width="800" alt="코드, 실행 결과, 타이머가 한 화면에 보이는 MyStudio">

## 소개

Mac의 기본 `gcc`는 이름만 같고 실제로는 Apple clang이라 `bits/stdc++.h`가 들어 있지 않습니다. MyStudio는 Homebrew의 GCC를 찾아 빌드하고, 코딩테스트에 필요한 기능을 버튼으로 모았습니다.

- **실행 결과 구분:** 성공, 컴파일 에러, 런타임 에러, 시간 초과를 색으로 나누고 CPU 시간과 메모리를 표시
- **테스트 케이스:** 예제 입력과 정답을 저장하고 한 번에 비교
- **함수로 이동:** 트랙패드로 함수를 세게 클릭하면 정의로 이동
- **디버깅:** 중단점, 한 줄씩 실행, 변수 확인
- **타이머:** 스톱워치와 제한 시간 카운트다운
- **GitHub 올리기:** 풀이 코드와 목차 수정을 커밋 하나로 업로드

## 구조

```mermaid
flowchart LR
  ui[화면<br>Monaco · xterm.js] <-->|IPC| main[Electron 메인]
  main --> gcc[GCC 빌드]
  gcc --> runner[runner<br>시간·메모리 측정]
  main <-->|LSP| clangd[clangd<br>자동완성·정의 이동]
  main <-->|DAP| lldb[lldb-dap<br>디버깅]
  main -->|git| repo[(코딩테스트 폴더)]
```

## 기록

- [문제상황](./문제상황)
- [문제해결](./문제해결)
- [배운점](./배운점)
