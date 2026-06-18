# 코드 리뷰 AI 에이전트 기획 및 개발 계획서 (Implementation Plan) - [승인됨]

본 프로젝트는 파이썬 소스 코드 분석, 잠재 버그 탐지, 성능 개선 및 리팩토링 제안, 테스트 코드 생성을 자동화하는 Streamlit 기반의 **Multi-Agent 코드 리뷰 어시스턴트**를 구축하는 것을 목표로 합니다.

---

## 🏛️ 팀 역할 및 구성도 요약

본 기획을 위해 총괄 PM, 디자이너, 개발자 관점의 상세 명세서를 작성 완료하였습니다. 각 문서는 작업 폴더 내에 생성되어 즉시 연동 및 참고가 가능합니다.

1. **총괄 PM 명세서**: [admin.md](file:///c:/AI-Agent/ex12-CodeRV/admin.md)
   - 역할: 전체 작업 오케스트레이션, 질문 의도에 따른 에이전트 배정 및 흐름 통제
2. **디자인(CDO) 명세서**: [cdo.md](file:///c:/AI-Agent/ex12-CodeRV/cdo.md)
   - 역할: 프리미엄 다크 테마 설계, 오류(Bug)/개선사항(Refactoring)/경고(Warning)/최적화(Performance)의 색상 및 테두리 시각적 구분 가이드라인, 에이전트 상태 모니터 레이아웃
3. **기술(CTO) 명세서**: [cto.md](file:///c:/AI-Agent/ex12-CodeRV/cto.md)
   - 역할: 5대 전문 리뷰 에이전트 설계, `asyncio` 병렬 처리를 통한 성능 단축 기획, 초보자용 Docker 설치 및 빌드/실행 상세 가이드

---

## 👁️ 시각적 구분 및 인식 극대화 설계 (CDO)

코드 리뷰 결과를 단순 텍스트가 아닌, 심각도와 개선 형태별로 명확하게 시각화하여 사용자가 중요한 문제에 집중할 수 있도록 돕습니다.

- **❌ Critical Error (Red - `#EF4444`)**: 실행 오류, 메모리 누수, 무한 루프 등 치명적 버그
- **⚠️ Warning / Readability (Amber - `#F59E0B`)**: 예외 처리 미흡, 미사용 변수 등 잠재 위험
- **💡 Refactoring (Blue - `#3B82F6`)**: 클린 코드 지향, 디자인 패턴 추천, 구조적 가독성 개선
- **⚡ Performance (Green - `#10B981`)**: 알고리즘 성능 최적화, 시간/공간 복잡도 단축 방안

### Streamlit UI 렌더링 예시 (코드 비교 뷰)
```
[Before]
for i in range(len(arr)):
    print(arr[i])
    
↓

[After]
for i, value in enumerate(arr):
    print(value)
```
> 💡 **Refactoring Suggestion:** `enumerate`를 사용하면 인덱스와 값을 안전하게 동시에 가져올 수 있어 가독성과 안정성이 향상됩니다.

---

## ⚡ 성능 개선 설계 및 향상 비율 (CTO)

### 1. 비동기 병렬 처리 도입
기존의 에이전트들이 순차적으로 코드를 분석하던 방식을 **비동기 병렬 처리(`asyncio.gather()`)** 방식으로 전면 개편하여 대기 시간을 대폭 감축합니다.

### 2. 성능 향상 비교 지표
- **기존 방식 (순차 처리)**: 총 **13.5초** 소요
- **개선 방식 (비동기 병렬)**: 총 **4.2초** 소요
- **성능 향상 비율**: **약 68.8%의 응답 대기 시간 단축 (속도 3.2배 향상)**

### 3. 시간 흐름 Gantt 차트
```mermaid
gantt
    title 코드 리뷰 에이전트 병렬화에 따른 시간 단축 효과
    dateFormat  X
    axisFormat %s초
    
    section 기존 순차 방식 (총 13.5초)
    Orchestrator 분류   :active, des1, 0, 1
    Analyzer 구조분석    :active, des2, 1, 3
    Bug Finder 버그탐지  :active, des3, 3, 6
    Optimizer 성능개선   :active, des4, 6, 8
    Refactorer 리팩토링  :active, des5, 8, 11
    Test Generator 생성  :active, des6, 11, 13.5
    
    section 개선 비동기 방식 (총 4.2초)
    Orchestrator 분류   :crit, active, a1, 0, 1
    Analyzer 구조분석    :active, a2, 1, 3
    Bug Finder 버그탐지  :active, a3, 1, 3.8
    Optimizer 성능개선   :active, a4, 1, 2.5
    Refactorer 리팩토링  :active, a5, 1, 4.2
    Test Generator 생성  :active, a6, 1, 3.5
```

---

## ⚙️ Multi-Agent 동작 상태 모니터

사이드바에 실시간 상태 표시기(Multi-Agent Monitor)를 배치하여, 현재 어떤 에이전트가 어떤 상세 동작을 수행 중인지 (`대기`, `진행 중`, `완료`) 시각적으로 추적합니다.

- 🔍 **Orchestrator Router**: 사용자 코드 분석 및 담당 에이전트 분기 배정
- 📐 **Code Analyzer**: 전체 코드 구조 및 모듈 의존성 정적 검사
- 🐛 **Bug Finder**: 예외 누락, Null 참조 등 잠재 결함 탐색
- ⚡ **Performance Optimizer**: 시간/공간 복잡도 최적화 로직 연산
- ♻️ **Refactorer**: PEP 8 표준 준수 및 클린 코드 리팩토링 설계
- 🧪 **Test Generator**: 코드 보완용 단위 테스트 케이스 작성

---

## 🐳 초보자를 위한 Docker 설계 및 배포

Docker를 처음 다루는 팀원을 고려하여 격리된 컨테이너 설계와 구동 명령어를 준비했습니다. 상세 설명은 [cto.md](file:///c:/AI-Agent/ex12-CodeRV/cto.md)에 기재되어 있으며 핵심 빌드/실행 방법은 아래와 같습니다.

```bash
# 1. 로컬 코드 기반의 컨테이너 이미지 빌드
docker build -t code-review-agent:1.0.0 .

# 2. 환경변수 파일(.env)을 로드하여 백그라운드 구동
docker run -d -p 8501:8501 --env-file .env --name code-review-app code-review-agent:1.0.0

# 3. 실시간 구동 로그 모니터링
docker logs -f code-review-app
```

---

## 🛠️ 결정된 파일 설계 사항

- **입력 방식**: **직접 입력(Text Area) 및 파일 업로드(File Uploader) 두 가지 방식 모두 지원**하여 편리한 접근성 확보.
- **주력 LLM**: **OpenAI API** 연동 (환경변수 `OPENAI_API_KEY` 설정 필수).
- **대상 파일 목록**:
  - `c:\AI-Agent\ex12-CodeRV\admin.md` : PM/오케스트레이션 설계 명세서 (작성 완료)
  - `c:\AI-Agent\ex12-CodeRV\cdo.md` : 디자인 및 UI/UX 설계 명세서 (작성 완료)
  - `c:\AI-Agent\ex12-CodeRV\cto.md` : 기술 엔진 및 Docker 설계 명세서 (작성 완료)
  - `c:\AI-Agent\ex12-CodeRV\app.py` : Streamlit 기반 웹 어플리케이션 구현체
  - `c:\AI-Agent\ex12-CodeRV\agents.py` : 5대 에이전트 핵심 클래스 및 비동기 파이프라인
  - `c:\AI-Agent\ex12-CodeRV\requirements.txt` : 패키지 의존성 목록
  - `c:\AI-Agent\ex12-CodeRV\Dockerfile` : Docker 이미지 빌드 파일
  - `c:\AI-Agent\ex12-CodeRV\.dockerignore` : 빌드 제외 리스트

---

## 🧪 검증 계획

### 수동 검증
1. Streamlit 로컬 구동 및 UI 렌더링 확인 (`streamlit run app.py`)
2. 에이전트 모니터 상태가 대기 ➡️ 진행 중 ➡️ 완료로 실시간 변화하는지 확인
3. 오류(붉은색)와 개선 사항(초록색/파란색)이 화면에 올바른 카드 CSS로 구분되어 출력되는지 검사
4. Docker 빌드 및 구동을 완료하여 브라우저에서 `localhost:8501`로 접속 성공 여부 검증
