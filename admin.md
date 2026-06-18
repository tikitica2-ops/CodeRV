# 👑 총괄책임자 (PM/Admin) 역할 기술서 - admin.md

* **호출 명령어**: `/admin`
* **담당자**: 총괄책임자 (PM / Admin)
* **목표**: 코드 리뷰 AI 에이전트 서비스의 요구사항 관리, 오케스트레이션 흐름 설계 및 품질 관리

---

## 📋 주요 역할 및 책임 (R&R)

### 1. 프로젝트 총괄 및 관리 (Project PM)
- **요구사항 조율**: 사용자(개발팀)의 요구사항을 수집하여 기획 및 마일스톤 관리.
- **통합 검수**: 디자이너(CDO)와 개발자(CTO)의 산출물이 유기적으로 결합되어 오작동이 없는지 통합 테스트 진행.
- **릴리즈 관리**: 버전 관리 및 Docker 배포 스케줄 관리.

### 2. 에이전트 오케스트레이션 및 라우팅 설계 (Orchestrator Design)
- 사용자가 입력한 코드 또는 파일 경로를 바탕으로 어떤 작업이 필요한지 의도를 분석하는 **Orchestrator** 정의.
- 질문 의도에 따라 알맞은 전문 에이전트로 라우팅하는 규칙 설계:
  - 단순 코드 가독성/리팩토링 요청 ➡️ `/refactor` (Refactorer Agent)
  - 실행 오류/버그 의심 질문 ➡️ `/bug` (Bug Finder Agent)
  - 응답 속도/메모리 비효율 개선 요청 ➡️ `/optimize` (Optimizer Agent)
  - 테스트 코드 작성 요청 ➡️ `/test` (Test Generator Agent)
  - 전체 구조 파악 및 정적 분석 ➡️ `/analyze` (Analyzer Agent)
  - 일괄 검사 ➡️ `/all` (모든 에이전트 동시 가동)

### 3. 형상관리 및 외부 API 연동 정책 수립
- **GitHub API 연동**: PR(Pull Request) 발생 시 자동으로 코드 리뷰 에이전트를 트리거하여 코멘트를 다는 웹훅(Webhook) 흐름 설계.
- **보안 및 키 관리**: OpenAI/Gemini API key 및 GitHub Access Token이 환경변수(`.env`)에 안전하게 저장되고 노출되지 않도록 통제.

---

## 🔗 관련 문서 및 워크플로우

- **디자인 설계서**: [cdo.md](file:///c/AI-Agent/ex12-CodeRV/cdo.md) (시각화 가이드 및 에이전트 상태 모니터 UI)
- **기술 설계서**: [cto.md](file:///c/AI-Agent/ex12-CodeRV/cto.md) (에이전트 엔진 로직 및 Docker 가이드)
- **동작 흐름도**:
  ```mermaid
  sequenceDiagram
      actor User as 사용자 (GitHub / Web UI)
      participant PM as PM Orchestrator
      participant Router as Agent Router
      participant CDO as CDO UI Component
      participant CTO as CTO Code Review Engine
      
      User->>PM: 코드 리뷰 요청 (코드 입력 또는 PR)
      PM->>CDO: 에이전트 상태 '진행 중' 표시 트리거
      PM->>Router: 입력 코드 분석 및 의도 파악
      Router->>CTO: 담당 에이전트 배정 (Bug/Refactor/Optimize 등)
      CTO->>CTO: 병렬 비동기 에이전트 실행 (LLM 분석)
      CTO->>PM: 결과 데이터 반환 (오류/개선사항 구분 데이터)
      PM->>CDO: 에이전트 상태 '완료' 표시 및 화면 렌더링
      CDO->>User: 시각적으로 구분된 코드 리뷰 결과 출력
  ```
