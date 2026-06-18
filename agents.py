import os
import json
import asyncio
from openai import AsyncOpenAI
from dotenv import load_dotenv

# Load environmental variables from .env
load_dotenv()

# Initialize OpenAI Async Client safely
api_key = os.getenv("OPENAI_API_KEY")

# If no API key is found, we run in Demo Mock Mode
IS_MOCK_MODE = not api_key

if not IS_MOCK_MODE:
    client = AsyncOpenAI(api_key=api_key)
else:
    client = None

# Custom System Prompts for specialized agents (supporting multi-language reviews, strictly Korean output)
PROMPTS = {
    "analyzer": (
        "You are an expert Code Analyzer. Your role is to examine the high-level structure, module dependencies, "
        "and general architecture of the provided programming code. Identify structural improvements.\n"
        "You MUST return all explanations, titles, and summaries strictly in Korean language.\n"
        "You MUST return your output in JSON format with the following keys:\n"
        "{\n"
        "  \"summary\": \"코드의 전반적인 구조적 한글 요약 설명.\",\n"
        "  \"reviews\": [\n"
        "    {\n"
        "      \"line\": 1, \n"
        "      \"severity\": \"info\",\n"
        "      \"title\": \"이슈 제목 (한글)\",\n"
        "      \"description\": \"이슈에 대한 상세 설명 및 개선 필요 이유 (한글).\",\n"
        "      \"before\": \"Code snippet as-is\",\n"
        "      \"after\": \"Proposed code snippet\"\n"
        "    }\n"
        "  ]\n"
        "}"
    ),
    "bug_finder": (
        "You are an expert Bug Hunting Agent. Your role is to identify critical bugs, syntax errors, null pointer/none references, "
        "infinite loops, resource leaks (files, connections not closed), and unhandled exceptions across various programming languages.\n"
        "You MUST return all explanations, titles, and reviews strictly in Korean language.\n"
        "You MUST return your output in JSON format with the following keys:\n"
        "{\n"
        "  \"reviews\": [\n"
        "    {\n"
        "      \"line\": 10,\n"
        "      \"severity\": \"critical\" or \"warning\",\n"
        "      \"title\": \"버그 설명 제목 (한글)\",\n"
        "      \"description\": \"이 버그가 발생하는 이유 및 방지 방법 설명 (한글).\",\n"
        "      \"before\": \"Buggy code line(s)\",\n"
        "      \"after\": \"Fixed code line(s)\"\n"
        "    }\n"
        "  ]\n"
        "}"
    ),
    "optimizer": (
        "You are an expert Performance Optimizer Agent. Your role is to examine time and space complexity (Big O), "
        "identify redundant iterations, slow API/database call structures, heavy memory usage, and suggest efficient, language-appropriate structures.\n"
        "You MUST return all explanations, titles, and reviews strictly in Korean language.\n"
        "You MUST return your output in JSON format with the following keys:\n"
        "{\n"
        "  \"reviews\": [\n"
        "    {\n"
        "      \"line\": 15,\n"
        "      \"severity\": \"performance\",\n"
        "      \"title\": \"성능 병목 요약 제목 (한글)\",\n"
        "      \"description\": \"개선 전후의 시간/공간 복잡도 비교 및 최적화 설명 (한글).\",\n"
        "      \"before\": \"Inefficient code line(s)\",\n"
        "      \"after\": \"Optimized code line(s)\"\n"
        "    }\n"
        "  ]\n"
        "}"
    ),
    "refactorer": (
        "You are an expert Code Refactoring Agent. Your role is to suggest clean code improvements, adhering to language-specific standard formatting rules "
        "(like PEP 8 for Python, standard style guides for JS/Java), DRY (Don't Repeat Yourself), SOLID principles, readability enhancements, and removal of dead code.\n"
        "You MUST return all explanations, titles, and reviews strictly in Korean language.\n"
        "You MUST return your output in JSON format with the following keys:\n"
        "{\n"
        "  \"reviews\": [\n"
        "    {\n"
        "      \"line\": 20,\n"
        "      \"severity\": \"info\",\n"
        "      \"title\": \"리팩토링 권장 요약 제목 (한글)\",\n"
        "      \"description\": \"코드를 더 깨끗하고 유지보수하기 좋게 만드는 방법 설명 (한글).\",\n"
        "      \"before\": \"Original code\",\n"
        "      \"after\": \"Refactored code\"\n"
        "    }\n"
        "  ]\n"
        "}"
    ),
    "test_generator": (
        "You are an expert Test Engineer Agent. Your role is to generate robust unit tests using standard libraries suited for the input language "
        "(e.g., unittest/pytest for Python, JUnit for Java, Jest/Mocha for JS) to test edge cases, success paths, and failure paths.\n"
        "You MUST return the review summaries and explanations strictly in Korean language (the test code itself should remain standard code).\n"
        "You MUST return your output in JSON format with the following keys:\n"
        "{\n"
        "  \"test_code\": \"Complete test code block ready to be written to a file.\",\n"
        "  \"reviews\": [\n"
        "    {\n"
        "      \"line\": 1,\n"
        "      \"severity\": \"info\",\n"
        "      \"title\": \"단위 테스트 생성 요약 (한글)\",\n"
        "      \"description\": \"단위 테스트 생성 및 보완 가이드 설명 (한글).\",\n"
        "      \"before\": \"\",\n"
        "      \"after\": \"\"\n"
        "    }\n"
        "  ]\n"
        "}"
    )
}

# Helper to mock reviews if API key is missing
def get_mock_review(agent_name: str, code_content: str) -> dict:
    """Generates realistic mock review results for local testing without an API key."""
    if agent_name == "analyzer":
        return {
            "summary": "코드 전반에 걸쳐 단순 루프와 기본 리스트 조작이 다수 발견되었습니다. 구조적 응집도를 높일 필요가 있습니다.",
            "reviews": [
                {
                    "line": 1,
                    "severity": "info",
                    "title": "모듈화 구조 개선 제안",
                    "description": "전역 범위에서 스크립트 형식으로 동작하는 대신, 함수나 클래스 블록으로 감싸 실행 진입점(__main__)을 설정할 것을 권장합니다.",
                    "before": "# 스크립트 시작 코드...",
                    "after": "def main():\n    # 메인 동작 코드...\nif __name__ == '__main__':\n    main()"
                }
            ]
        }
    elif agent_name == "bug_finder":
        return {
            "reviews": [
                {
                    "line": 4,
                    "severity": "critical",
                    "title": "예외 처리 누락 위험",
                    "description": "I/O 작업(파일 읽기, 네트워크 요청) 도중 파일 유실이나 권한 오류 등으로 프로그램이 강제 종료될 수 있습니다. try-except 블록을 사용하십시오.",
                    "before": "f = open('data.txt', 'r')\ndata = f.read()",
                    "after": "try:\n    with open('data.txt', 'r') as f:\n        data = f.read()\nexcept FileNotFoundError:\n    data = ''\n    print('파일을 찾을 수 없습니다.')"
                }
            ]
        }
    elif agent_name == "optimizer":
        return {
            "reviews": [
                {
                    "line": 8,
                    "severity": "performance",
                    "title": "멤버 탐색 최적화 (O(N) -> O(1))",
                    "description": "반복문 내부에서 대규모 리스트의 멤버십 연산(in)을 수행하면 매번 O(N)의 시간이 걸려 성능 저하를 유발합니다. Set/Hash 자료구조로 캐싱하면 O(1)로 가속화됩니다.",
                    "before": "for item in target_items:\n    if item in large_list:\n        process(item)",
                    "after": "large_set = set(large_list)\nfor item in target_items:\n    if item in large_set:\n        process(item)"
                }
            ]
        }
    elif agent_name == "refactorer":
        return {
            "reviews": [
                {
                    "line": 12,
                    "severity": "info",
                    "title": "인덱스 추출 가독성 향상",
                    "description": "인덱스로 수동으로 원소에 접근하는 구문은 권장하지 않습니다. 언어별 반복 구조체(예: Python의 enumerate)를 사용하여 안전하고 명확하게 인덱스와 요소를 추출하십시오.",
                    "before": "for i in range(len(arr)):\n    print(i, arr[i])",
                    "after": "for i, value in enumerate(arr):\n    print(i, value)"
                }
            ]
        }
    elif agent_name == "test_generator":
        return {
            "test_code": "import unittest\nfrom app import my_function\n\nclass TestMyFunction(unittest.TestCase):\n    def test_success(self):\n        # 성공 케이스 검증\n        self.assertEqual(my_function(10), 20)\n        \n    def test_failure_edge(self):\n        # 예외 상황 검증\n        with self.assertRaises(ValueError):\n            my_function(-1)\n\nif __name__ == '__main__':\n    unittest.main()",
            "reviews": [
                {
                    "line": 1,
                    "severity": "info",
                    "title": "단위 테스트 코드 설계 완료",
                    "description": "성공 로직과 예외 처리 경계값을 골고루 점검할 수 있는 단위 테스트 코드가 자동 생성되었습니다. 우측 테스트 코드 패널에서 확인할 수 있습니다.",
                    "before": "",
                    "after": ""
                }
            ]
        }
    return {"reviews": []}


class BaseReviewAgent:
    """Base class for all review agents."""
    def __init__(self, name: str, display_name: str, icon: str):
        self.name = name
        self.display_name = display_name
        self.icon = icon
        self.system_prompt = PROMPTS.get(name, "You are a senior developer.")

    async def run_review(self, code_content: str, language: str = "python", progress_dict: dict = None) -> dict:
        """Call LLM API asynchronously to analyze the code, updating shared status dict safely."""
        import datetime
        print(f"[{datetime.datetime.now()}] >>> {self.display_name} START", flush=True)
        # Update progress dict safely (Thread-safe, avoids Streamlit session state context issues)
        if progress_dict is not None:
            progress_dict[self.name] = {
                "status": "진행 중",
                "detail": f"{self.display_name}가 코드를 분석 중입니다...",
                "icon": self.icon
            }
        
        try:
            if IS_MOCK_MODE:
                # Simulate network delay for realistic experience
                await asyncio.sleep(1.5)
                result = get_mock_review(self.name, code_content)
            else:
                response = await client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": self.system_prompt},
                        {"role": "user", "content": f"Analyze this {language} code. You MUST write all textual fields (summary, title, and description) strictly in Korean language. Translate technical terms if needed:\n\n```{language}\n{code_content}\n```"}
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.2
                )
                raw_content = response.choices[0].message.content
                result = json.loads(raw_content)

            # Mark status as completed
            if progress_dict is not None:
                progress_dict[self.name] = {
                    "status": "완료",
                    "detail": "분석 성공 및 피드백 도출 완료",
                    "icon": self.icon
                }
            print(f"[{datetime.datetime.now()}] <<< {self.display_name} END", flush=True)
            return result
        except Exception as e:
            print(f"[{datetime.datetime.now()}] !!! {self.display_name} ERROR: {e}", flush=True)
            if progress_dict is not None:
                progress_dict[self.name] = {
                    "status": "대기",
                    "detail": f"에러 발생: {str(e)[:40]}",
                    "icon": self.icon
                }
            return {
                "reviews": [
                    {
                        "line": 1,
                        "severity": "critical",
                        "title": f"{self.display_name} 실행 에러",
                        "description": f"분석을 수행하는 도중 예외가 발생했습니다: {e}",
                        "before": "",
                        "after": ""
                    }
                ]
            }


class Orchestrator:
    """Coordinates and routes review requests to parallel agents."""
    def __init__(self):
        self.agents = {
            "analyzer": BaseReviewAgent("analyzer", "구조 분석 에이전트", "📐"),
            "bug_finder": BaseReviewAgent("bug_finder", "버그 탐지 에이전트", "🐛"),
            "optimizer": BaseReviewAgent("optimizer", "성능 최적화 에이전트", "⚡"),
            "refactorer": BaseReviewAgent("refactorer", "코드 리팩토러 에이전트", "♻️"),
            "test_generator": BaseReviewAgent("test_generator", "테스트 생성 에이전트", "🧪")
        }

    async def execute_all_reviews(self, code_content: str, selected_agents: list, language: str = "python", progress_dict: dict = None) -> dict:
        """Run multiple agents concurrently using asyncio.gather, updating progress dict safely."""
        # 1. Orchestrator Analysis Starts
        if progress_dict is not None:
            progress_dict["orchestrator"] = {
                "status": "진행 중",
                "detail": f"분석 요청 접수. 구동 에이전트: {len(selected_agents)}개",
                "icon": "🔍"
            }
            
            # Reset active/inactive keys in progress dictionary
            for key in self.agents.keys():
                if key not in selected_agents:
                    progress_dict[key] = {
                        "status": "대기",
                        "detail": "선택 해제됨",
                        "icon": self.agents[key].icon
                    }
                else:
                    progress_dict[key] = {
                        "status": "대기",
                        "detail": "실행 대기 중",
                        "icon": self.agents[key].icon
                    }

        await asyncio.sleep(0.6)  # Visual pause for smooth UX transition
        
        if progress_dict is not None:
            progress_dict["orchestrator"] = {
                "status": "완료",
                "detail": f"에이전트 병렬 기동 분기 배정 완료",
                "icon": "🔍"
            }

        # 2. Build tasks
        tasks = []
        active_keys = []
        for key in selected_agents:
            if key in self.agents:
                tasks.append(self.agents[key].run_review(code_content, language, progress_dict))
                active_keys.append(key)

        # 3. Concurrent Execution
        results = await asyncio.gather(*tasks)
        
        
        # 4. Consolidate results
        consolidated = {
            "summary": "",
            "reviews": [],
            "test_code": ""
        }
        
        for key, res in zip(active_keys, results):
            if "summary" in res and res["summary"]:
                consolidated["summary"] = res["summary"]
            if "reviews" in res:
                for item in res["reviews"]:
                    item["agent_source"] = key
                consolidated["reviews"].extend(res["reviews"])
            if "test_code" in res and res["test_code"]:
                consolidated["test_code"] = res["test_code"]
                
        return consolidated
