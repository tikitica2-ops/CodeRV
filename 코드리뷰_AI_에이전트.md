# 코드 리뷰 AI 에이전트 [4~6팀]

## 주요 기능

- **코드 분석** — 코드 구조와 품질을 자동으로 점검
- **버그 탐지** — 잠재적 오류와 결함 식별
- **성능 개선** — 비효율적인 로직 및 병목 구간 진단
- **리팩토링 제안** — 더 읽기 쉽고 유지보수하기 좋은 코드로 개선 권장
- **테스트 코드 생성** — 기능 검증을 위한 테스트 케이스 자동 작성

## 사용 기술

| 구분 | 기술 |
|------|------|
| 언어 | Python |
| 형상 관리 | GitHub API |
| AI 엔진 | LLM API |
| 실행 환경 | Docker |

## 동작 예시

```python
# Before
for i in range(len(arr)):
    print(arr[i])
```

↓

```python
# After
for i, value in enumerate(arr):
    print(value)
```

> 💡 `enumerate` 사용을 권장합니다.
