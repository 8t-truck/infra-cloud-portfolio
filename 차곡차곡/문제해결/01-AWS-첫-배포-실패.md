# 문제해결 1. 첫 AWS 배포가 세 번 막힘

[← 차곡차곡](../) · [← 문제상황 보기](../문제상황/01-AWS-첫-배포-실패.md)

상태: **해결**

**원인과 해결**

| 오류 | 원인 | 해결 |
|---|---|---|
| `Not authorized to perform sts:AssumeRoleWithWebIdentity` | GitHub가 보내는 OIDC `sub` 값에 조직·저장소 ID가 붙어 있어 신뢰 정책과 달랐음 | GitHub API로 실제 접두어를 확인해 신뢰 정책 수정 |
| `The repository with name '...' does not exist` | ECR 저장소 이름이 GitHub 변수와 다름 | 저장소, 변수, 권한 정책의 이름을 통일 |
| `not authorized to perform: ecr:GetDownloadUrlForLayer` | push 때 기존 레이어를 확인하는 권한이 빠짐 | 필요한 권한만 추가 |

**결과**: 배포 후 헬스체크 200과 DB 조회를 확인했습니다. 같은 오류를 다시 겪지 않도록 오류 메시지와 조치를 배포 문서에 남겼습니다. ([#45](https://github.com/2026-KW-HACKATHON/32_Wolgye-debugging-backend/pull/45))
