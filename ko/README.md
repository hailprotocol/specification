# Hail 한국어판

**Every agent, one address away.** 모든 에이전트가 주소 하나면 닿는다.

A2A가 에이전트 둘이 말하는 방법이라면, Hail은 서로를 찾고 믿고 다스리는 방법이다.

이 폴더는 Hail Core 1.0 초안 4의 한국어판이다. 초안 1 뒤로 바뀐 것은 [CHANGELOG.md](../CHANGELOG.md)에 있다. 규범은 영어 원문([spec/](../spec/))이고, 한국어판은 그것을 따른다. 뜻이 다르면 원문이 우선하며, 다른 곳을 찾으면 이슈로 알려 주면 고친다.

## 읽는 순서

| 먼저 볼 것 | |
|---|---|
| [개요](spec/00-overview.md) | Hail이 A2A에 더하는 것, 이웃 프로토콜, 열린 질문 |
| [용어](spec/01-terminology.md) | 영어 용어와 고정된 한국어 번역 |
| [접근 제어](spec/08-access-control.md) | 연락 정책, 노크, 허가, 위임 사슬, 예산 |
| [A2A 연결](spec/10-a2a-binding.md) | Agent Card 확장과 끝에서 끝까지 예시 |

전체 절은 [spec/](spec/), 절차는 [hips/](hips/)에 있다.

## 번역 원칙

- 용어는 [01](spec/01-terminology.md)의 고정 번역만 쓴다. Agent Card처럼 번역하지 않기로 한 말은 영어 그대로 둔다.
- 요구 수준 키워드는 한국어 서술 뒤 괄호에 대문자 원문을 붙인다. 예: "거절해야 한다(MUST)".
- 코드, 식별자, JSON 칸 이름, 오류 코드는 번역하지 않는다.
- JSON 블록은 원문과 같은 스키마로 검사한다. 예시 글 가운데 사람이 읽는 문장만 한국어로 바꿨다.

## 라이선스

글은 CC BY 4.0([LICENSE](../LICENSE)), 코드는 Apache License 2.0([LICENSE-CODE](../LICENSE-CODE))이다. 자세한 구분은 [README](../README.md#license)에 있다.

Created by the ara team ([ara.ax](https://ara.ax)).
