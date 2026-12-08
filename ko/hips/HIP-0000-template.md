# HIP-NNNN: 제목

| 칸 | 값 |
|---|---|
| HIP | NNNN(편집자가 매김) |
| Title | 짧은 제목 |
| Author | 이름, 연락처 |
| Status | Draft |
| Type | Core, Process, Informational 가운데 하나 |
| Created | YYYY-MM-DD |
| Requires | 기대는 HIP, 없으면 none |
| Replaces | 대신하는 HIP, 없으면 none |

HIP는 영어로 쓰는 것이 원칙이다. 이 한국어 템플릿은 칸의 뜻을 설명하려고 둔다.

## 요약

한 문단: 무엇이 누구에게 바뀌는가.

## 동기

어떤 문제를 푸는가? 역도메인 네임스페이스의 확장으로는 왜 안 되는가?

## 명세

BCP 14 키워드로 쓴 정확한 변경. HIP가 초안인 동안 새 이름은 `hail.hip<N>.` 접두, 오류 코드는 `HAIL_HIP<N>_`, 경로는 `/_hail/hip<N>/v1/`, 스키마는 `https://hailprotocol.org/schema/hip<N>/` 아래를 쓴다. N은 앞자리 0을 뺀 HIP 번호다.

## 호환성

이것을 구현한 서버가 구현하지 않은 서버와 이야기하면 어떻게 되는가.

## 보안과 개인정보

새로 생기는 위협과 다루는 법. [spec/12](../spec/12-security.md)와 [spec/13](../spec/13-privacy.md)을 참고한다.

## 시험 벡터와 스키마

`vectors/`, `schemas/`, `examples/` 아래 어떤 파일을 더하거나 바꾸는가.

## 대안

달리 무엇을 검토했고 왜 고르지 않았는가.

## 구현

구현 링크. 받아들여지려면 적어도 하나가 있어야 한다.
