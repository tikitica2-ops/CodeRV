# 🎨 디자인책임자 (CDO) 역할 기술서 - cdo.md

* **호출 명령어**: `/cdo`
* **담당자**: 디자인책임자 (CDO)
* **목표**: Streamlit 기반의 프리미엄 UI/UX 구축, 오류/개선사항의 명확한 시각적 인지 설계, Multi-Agent 상태 모니터 기획

---

## 🎨 UI/UX 디자인 시스템 및 테마 정의

### 1. 프리미엄 다크 글래스모피즘 (Glassmorphism) 테마
- **기본 배경색 (`backgroundColor`)**: `#0F172A` (Slate 900 - 차분하고 프로페셔널한 어두운 네이비)
- **보조 배경색 (`secondaryBackgroundColor`)**: `#1E293B` (Slate 800 - 사이드바 및 카드 배경)
- **강조 색상 (`primaryColor`)**: `#6366F1` (Indigo 500 - 시선 집중 및 주요 컴포넌트)
- **글꼴 (Typography)**: `Inter`, `Outfit` (영문 및 코드 가독성 극대화), `Noto Sans KR` (한글의 선명함 제공)

---

## 👁️ 오류 및 개선 사항의 명확한 시각적 구분 설계

사용자가 코드 분석 결과를 한눈에 파악하고 즉각 대응할 수 있도록 심각도와 성격에 따라 엄격한 컬러 배지와 박스 테두리를 부여합니다.

| 분류 | 등급 | 색상 코드 | 시각적 특징 | 적용 UI 요소 |
| :--- | :--- | :--- | :--- | :--- |
| **치명적 오류 (Bug/Error)** | Critical | `#EF4444` (Red) | 붉은색 테두리 및 ❌ 아이콘 적용, `Error` 경고창 | 실행 불가, 문법 오류, 메모리 누수, 무한 루프 등 |
| **경고 및 가독성 (Warning)** | Major | `#F59E0B` (Amber) | 황색 테두리 및 ⚠️ 아이콘 적용, `Warning` 경고창 | 예외 처리 미흡, 미사용 변수, 타입 불일치 등 |
| **코드 개선 (Refactoring)** | Info | `#3B82F6` (Blue) | 파란색 테두리 및 💡 아이콘 적용, `Info` 박스 | 더 나은 변수명, 디자인 패턴 적용, 유지보수성 향상 |
| **성능 최적화 (Optimization)** | Performance | `#10B981` (Green) | 초록색 테두리 및 ⚡ 아이콘 적용, `Success` 박스 | 비효율적 반복문 개선, 데이터 구조 최적화, 속도 향상 |

### 🛠️ Streamlit Custom CSS 구현 명세
```css
/* 오류 카드 스타일 */
.review-card-bug {
    background-color: rgba(239, 68, 68, 0.08);
    border: 1px solid rgba(239, 68, 68, 0.3);
    border-left: 5px solid #EF4444;
    padding: 1rem;
    border-radius: 8px;
    margin-bottom: 1rem;
}

/* 개선 사항 카드 스타일 */
.review-card-refactor {
    background-color: rgba(59, 130, 246, 0.08);
    border: 1px solid rgba(59, 130, 246, 0.3);
    border-left: 5px solid #3B82F6;
    padding: 1rem;
    border-radius: 8px;
    margin-bottom: 1rem;
}

/* 성능 최적화 카드 스타일 */
.review-card-optimize {
    background-color: rgba(16, 185, 129, 0.08);
    border: 1px solid rgba(16, 185, 129, 0.3);
    border-left: 5px solid #10B981;
    padding: 1rem;
    border-radius: 8px;
    margin-bottom: 1rem;
}
```

---

## ⚙️ Multi-Agent 상태 모니터 UI 설계

각 리뷰 에이전트의 수행 상태를 실시간으로 사이드바에 표시하여 시스템이 멈추지 않고 일하고 있음을 유저에게 각인시킵니다.

### 1. 상태값 정의
- `대기 (Idle)`: 회색 배지 (`#94A3B8`), 불투명도 0.5
- `진행 중 (Running)`: 파란색 깜빡이는 배지 (`#3B82F6` + pulse 애니메이션)
- `완료 (Completed)`: 녹색 배지 (`#10B981`)

### 2. 에이전트 목록 및 아이콘
- 🔍 **Orchestrator Router**: 사용자 요청 분류 및 에이전트 배정
- 📐 **Code Analyzer**: 전체 코드 구조 및 품질 평가
- 🐛 **Bug Finder**: 버그 및 예외 처리 탐지
- ⚡ **Performance Optimizer**: 실행 속도 및 리소스 최적화
- ♻️ **Refactorer**: 가독성 및 디자인 패턴 개선 제안
- 🧪 **Test Generator**: 단위 테스트 케이스 자동 구성
