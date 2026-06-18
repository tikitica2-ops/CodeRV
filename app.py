import asyncio
import os
import streamlit as st
import threading
import time
from dotenv import load_dotenv
from agents import Orchestrator, IS_MOCK_MODE

# Load .env variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI Code Reviewer",
    page_icon="⚡",
    layout="wide"
)

# Supported programming languages map
SUPPORTED_LANGUAGES = {
    "Python": "python",
    "Java": "java",
    "JavaScript": "javascript",
    "TypeScript": "typescript",
    "C++": "cpp",
    "Go": "go",
    "Rust": "rust",
    "HTML": "html",
    "CSS": "css",
    "SQL": "sql",
    "C#": "csharp"
}

# File extension map to auto-detect languages
EXTENSION_TO_LANG = {
    ".py": "Python",
    ".java": "Java",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".cpp": "C++",
    ".h": "C++",
    ".go": "Go",
    ".rs": "Rust",
    ".html": "HTML",
    ".css": "CSS",
    ".sql": "SQL",
    ".cs": "C#"
}

# Initialize Session State
if "agent_states" not in st.session_state:
    st.session_state.agent_states = {
        "orchestrator": {"status": "대기", "detail": "-", "icon": "🔍"},
        "analyzer": {"status": "대기", "detail": "-", "icon": "📐"},
        "bug_finder": {"status": "대기", "detail": "-", "icon": "🐛"},
        "optimizer": {"status": "대기", "detail": "-", "icon": "⚡"},
        "refactorer": {"status": "대기", "detail": "-", "icon": "♻️"},
        "test_generator": {"status": "대기", "detail": "-", "icon": "🧪"}
    }
if "review_result" not in st.session_state:
    st.session_state.review_result = None
if "reviewed_code" not in st.session_state:
    st.session_state.reviewed_code = ""
if "detected_language" not in st.session_state:
    st.session_state.detected_language = "Python"
if "text_code" not in st.session_state:
    st.session_state.text_code = ""
if "last_uploaded_file_name" not in st.session_state:
    st.session_state.last_uploaded_file_name = ""

if "reset_counter" not in st.session_state:
    st.session_state.reset_counter = 0

# Dynamic Thread-polling states
if "review_running" not in st.session_state:
    st.session_state.review_running = False
if "result_holder" not in st.session_state:
    st.session_state.result_holder = None
if "progress_dict" not in st.session_state:
    st.session_state.progress_dict = {}

# Inject Custom CSS for Premium UI/UX (Dynamic Light/Dark Mode Contrast Support)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=JetBrains+Mono:wght@400;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', 'Noto Sans KR', sans-serif;
    }
    
    .stCodeBlock, code, pre {
        font-family: 'JetBrains Mono', monospace !important;
    }
    
    /* Title Stylings */
    .title-gradient {
        background: linear-gradient(135deg, #6366F1 0%, #A855F7 50%, #EC4899 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 3.2rem;
        margin-bottom: 0.2rem;
        letter-spacing: -0.02em;
    }
    
    /* Dynamic Subtitle Text for Light/Dark Mode Contrast */
    .subtitle-text {
        font-size: 1.1rem;
        color: #334155; /* Dark Slate for Light Mode */
        margin-bottom: 2rem;
        font-weight: 400;
    }
    @media (prefers-color-scheme: dark) {
        .subtitle-text {
            color: #94A3B8; /* Light Slate for Dark Mode */
            font-weight: 300;
        }
    }

    /* Glassmorphic Side Monitor Cards with Dynamic Theme Contrast (Compact & Sleek) */
    .monitor-card {
        background: rgba(241, 245, 249, 0.95); /* Light mode card background */
        border: 2px solid rgba(15, 23, 42, 0.08); 
        border-radius: 10px;
        padding: 0.5rem 0.8rem; /* Compact padding */
        margin-bottom: 0.45rem; /* Compact margin spacing */
        box-shadow: 0 2px 4px -1px rgba(0, 0, 0, 0.05);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    @media (prefers-color-scheme: dark) {
        .monitor-card {
            background: rgba(15, 23, 42, 0.9); /* Dark mode card background */
            border: 2px solid rgba(255, 255, 255, 0.15);
            box-shadow: 0 4px 8px -2px rgba(0, 0, 0, 0.3);
        }
    }
    
    .monitor-card:hover {
        border-color: rgba(99, 102, 241, 0.6);
        transform: translateY(-1px);
    }
    
    .monitor-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
    }
    
    .monitor-title {
        font-weight: 700;
        font-size: 0.85rem; /* Sleek font-size to prevent wrap */
        color: #0F172A; /* Dark title for Light Mode */
    }
    @media (prefers-color-scheme: dark) {
        .monitor-title {
            color: #F8FAFC; /* Light title for Dark Mode */
        }
    }
    
    /* Highly Visible Badges with Non-wrapping Bold White Text */
    .status-badge {
        font-size: 0.7rem;
        font-weight: 800;
        padding: 0.2rem 0.5rem; /* Sleek padding */
        border-radius: 4px;
        text-transform: uppercase;
        white-space: nowrap;
        display: inline-block;
        text-align: center;
    }
    .status-idle {
        background-color: #475569 !important; /* Vivid Slate Grey */
        color: #F8FAFC !important;
        border: 1px solid #64748B;
    }
    .status-running {
        background-color: #2563EB !important; /* Bright Blue */
        color: #FFFFFF !important;
        border: 1px solid #3B82F6;
        animation: pulse-glow 1.2s infinite alternate;
    }
    .status-completed {
        background-color: #16A34A !important; /* Deep Green */
        color: #FFFFFF !important;
        border: 1px solid #22C55E;
    }
    
    .monitor-detail {
        font-size: 0.75rem; /* Slightly smaller detail text */
        color: #334155; /* Clear dark text for Light Mode */
        margin-top: 0.25rem;
        line-height: 1.35;
    }
    @media (prefers-color-scheme: dark) {
        .monitor-detail {
            color: #CBD5E1; /* Clear light text for Dark Mode */
        }
    }
    
    @keyframes pulse-glow {
        0% { box-shadow: 0 0 4px rgba(59, 130, 246, 0.4); opacity: 0.8; }
        100% { box-shadow: 0 0 16px rgba(59, 130, 246, 0.8); opacity: 1; }
    }

    /* Result Cards */
    .result-card {
        background: rgba(241, 245, 249, 0.85); /* Highly readable Slate grey base for Light Mode */
        border: 1px solid rgba(15, 23, 42, 0.1);
        border-radius: 12px;
        padding: 1.25rem;
        margin-bottom: 1.25rem;
        border-left: 6px solid #64748B;
    }
    @media (prefers-color-scheme: dark) {
        .result-card {
            background: rgba(30, 41, 59, 0.35); /* Dark Mode card background */
            border: 1px solid rgba(255, 255, 255, 0.08);
        }
    }
    
    /* Result card content elements with perfect contrast */
    .card-title {
        color: #0F172A !important; /* Dark color for Light Mode */
        font-weight: 700 !important;
    }
    @media (prefers-color-scheme: dark) {
        .card-title {
            color: #F8FAFC !important; /* White color for Dark Mode */
        }
    }
    
    .card-detail {
        color: #334155 !important; /* Dark Slate for Light Mode */
        font-size: 0.9rem;
    }
    @media (prefers-color-scheme: dark) {
        .card-detail {
            color: #CBD5E1 !important; /* Light Slate for Dark Mode */
        }
    }
    
    .card-line-number {
        color: #475569 !important;
    }
    @media (prefers-color-scheme: dark) {
        .card-line-number {
            color: #94A3B8 !important;
        }
    }
    
    /* Dynamic Severity Borders & Backgrounds */
    .card-critical {
        border-left-color: #EF4444 !important;
        background: rgba(239, 68, 68, 0.05);
        border-color: rgba(239, 68, 68, 0.15);
    }
    .card-warning {
        border-left-color: #F59E0B !important;
        background: rgba(245, 158, 11, 0.05);
        border-color: rgba(245, 158, 11, 0.15);
    }
    .card-performance {
        border-left-color: #10B981 !important;
        background: rgba(16, 185, 129, 0.05);
        border-color: rgba(16, 185, 129, 0.15);
    }
    .card-info {
        border-left-color: #3B82F6 !important;
        background: rgba(59, 130, 246, 0.05);
        border-color: rgba(59, 130, 246, 0.15);
    }

    /* Severity badges */
    .badge-severity {
        font-size: 0.7rem;
        font-weight: 700;
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        color: white;
        margin-right: 0.5rem;
    }
    .badge-critical { background-color: #EF4444; }
    .badge-warning { background-color: #F59E0B; color: #1E293B; }
    .badge-performance { background-color: #10B981; }
    .badge-info { background-color: #3B82F6; }
    
    .badge-agent {
        font-size: 0.7rem;
        font-weight: 500;
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        background-color: rgba(0, 0, 0, 0.06);
        color: #1E293B;
        border: 1px solid rgba(0, 0, 0, 0.08);
    }
    @media (prefers-color-scheme: dark) {
        .badge-agent {
            background-color: rgba(255, 255, 255, 0.08);
            color: #E2E8F0;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
    }
</style>
""", unsafe_allow_html=True)

# Helper to render the sidebar workflow monitor
def render_sidebar_monitor():
    st.sidebar.markdown("### ⚙️ Multi-Agent Monitor")
    states = st.session_state.agent_states
    
    names = {
        "orchestrator": "오케스트레이터 (Orchestrator)",
        "analyzer": "구조 분석 (Analyzer)",
        "bug_finder": "버그 탐지 (Bug Finder)",
        "optimizer": "성능 최적화 (Optimizer)",
        "refactorer": "코드 리팩토러 (Refactorer)",
        "test_generator": "테스트 생성 (Test Generator)"
    }
    
    for key, val in states.items():
        status = val["status"]
        detail = val["detail"]
        icon = val["icon"]
        name = names.get(key, key)
        
        status_class = "status-idle"
        if status == "진행 중":
            status_class = "status-running"
        elif status == "완료":
            status_class = "status-completed"
            
        card_html = f"""
        <div class="monitor-card">
            <div class="monitor-header">
                <span class="monitor-title">{icon} {name}</span>
                <span class="status-badge {status_class}">{status}</span>
            </div>
            <div class="monitor-detail">{detail}</div>
        </div>
        """
        st.sidebar.markdown(card_html, unsafe_allow_html=True)

# Sidebar layout
with st.sidebar:
    st.markdown("### 🏛️ AI Code Reviewer")
    
    # Render Workflow Monitor at the top of the sidebar
    render_sidebar_monitor()
    
    st.markdown("---")
    
    # Reset button at the bottom of the sidebar
    if st.button("🧹 대화 및 기록 초기화", use_container_width=True):
        st.session_state.review_result = None
        st.session_state.reviewed_code = ""
        st.session_state.detected_language = "Python"
        st.session_state.review_running = False
        st.session_state.result_holder = None
        st.session_state.text_code = ""
        st.session_state.last_uploaded_file_name = ""
        st.session_state.reset_counter += 1
        st.session_state.progress_dict = {
            "orchestrator": {"status": "대기", "detail": "-", "icon": "🔍"},
            "analyzer": {"status": "대기", "detail": "-", "icon": "📐"},
            "bug_finder": {"status": "대기", "detail": "-", "icon": "🐛"},
            "optimizer": {"status": "대기", "detail": "-", "icon": "⚡"},
            "refactorer": {"status": "대기", "detail": "-", "icon": "♻️"},
            "test_generator": {"status": "대기", "detail": "-", "icon": "🧪"}
        }
        st.session_state.agent_states = st.session_state.progress_dict.copy()
        st.rerun()

# Header Section
st.markdown('<div class="title-gradient">AI Code Reviewer</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle-text">코드 품질 분석 · 버그 탐지 · 보안 진단 · 성능 최적화</div>', unsafe_allow_html=True)

# Generate keys using reset_counter to support clear functionality
current_upload_key = f"uploaded_file_{st.session_state.reset_counter}"
current_text_key = f"text_code_{st.session_state.reset_counter}"

# Main UI Tabs: Two-way Input Modes
tab_input, tab_file = st.tabs(["⌨️ 소스 코드 직접 입력", "📂 코드 파일 업로드"])

# Handle File Upload Tab
with tab_file:
    file_types = ["py", "java", "js", "ts", "cpp", "h", "go", "rs", "html", "css", "sql", "cs"]
    uploaded_file = st.file_uploader(
        "리뷰 대상 소스코드 파일을 업로드하십시오.", 
        type=file_types,
        key=current_upload_key
    )

# Resolve active code contents first based on widget inputs
code_to_review = ""
detected_from_file = None

if current_upload_key in st.session_state and st.session_state[current_upload_key] is not None:
    try:
        uploaded_file = st.session_state[current_upload_key]
        code_to_review = uploaded_file.getvalue().decode("utf-8")
        file_ext = os.path.splitext(uploaded_file.name)[1].lower()
        detected_from_file = EXTENSION_TO_LANG.get(file_ext, "Python")
    except Exception as e:
        st.error(f"❌ 파일 로드 중 오류: {e}")
elif current_text_key in st.session_state and st.session_state[current_text_key]:
    code_to_review = st.session_state[current_text_key]

# If a new file was uploaded, sync detected language, copy content, and reset states back to "대기"
if detected_from_file and st.session_state.get("last_uploaded_file_name") != st.session_state[current_upload_key].name:
    st.session_state.detected_language = detected_from_file
    st.session_state.last_uploaded_file_name = st.session_state[current_upload_key].name
    st.session_state[current_text_key] = code_to_review
    st.session_state.review_result = None
    st.session_state.reviewed_code = ""
    st.session_state.progress_dict = {
        "orchestrator": {"status": "대기", "detail": "-", "icon": "🔍"},
        "analyzer": {"status": "대기", "detail": "-", "icon": "📐"},
        "bug_finder": {"status": "대기", "detail": "-", "icon": "🐛"},
        "optimizer": {"status": "대기", "detail": "-", "icon": "⚡"},
        "refactorer": {"status": "대기", "detail": "-", "icon": "♻️"},
        "test_generator": {"status": "대기", "detail": "-", "icon": "🧪"}
    }
    st.session_state.agent_states = st.session_state.progress_dict.copy()
    st.rerun()

# If file is cleared, clear cached filename and reset states back to "대기"
if (current_upload_key not in st.session_state or st.session_state[current_upload_key] is None) and st.session_state.get("last_uploaded_file_name"):
    st.session_state.last_uploaded_file_name = ""
    st.session_state.review_result = None
    st.session_state.reviewed_code = ""
    st.session_state.progress_dict = {
        "orchestrator": {"status": "대기", "detail": "-", "icon": "🔍"},
        "analyzer": {"status": "대기", "detail": "-", "icon": "📐"},
        "bug_finder": {"status": "대기", "detail": "-", "icon": "🐛"},
        "optimizer": {"status": "대기", "detail": "-", "icon": "⚡"},
        "refactorer": {"status": "대기", "detail": "-", "icon": "♻️"},
        "test_generator": {"status": "대기", "detail": "-", "icon": "🧪"}
    }
    st.session_state.agent_states = st.session_state.progress_dict.copy()

# Now that language detection and file sync is completed, render information on tab_file
if current_upload_key in st.session_state and st.session_state[current_upload_key] is not None:
    with tab_file:
        st.info(f"📂 파일명: **{st.session_state[current_upload_key].name}** ({len(code_to_review)} Bytes) 로드 완료")

# Selector for language (rendered right above code preview)
lang_list = list(SUPPORTED_LANGUAGES.keys())
default_index = lang_list.index(st.session_state.detected_language) if st.session_state.detected_language in lang_list else 0

col_lang_sel, _ = st.columns([1.5, 2.5])
with col_lang_sel:
    selected_lang_name = st.selectbox(
        "리뷰 대상 언어 선택",
        options=lang_list,
        index=default_index,
        help="파일 업로드 시 확장자에 따라 자동으로 언어가 선택됩니다."
    )
    selected_lang_code = SUPPORTED_LANGUAGES[selected_lang_name]
    st.session_state.detected_language = selected_lang_name

# Text Input tab (using selected_lang_name to resolve placeholder)
with tab_input:
    placeholder_codes = {
        "Python": "def calculate(n):\n    return n * 2",
        "Java": "public class Main {\n    public static void main(String[] args) {\n        System.out.println(\"Hello\");\n    }\n}",
        "JavaScript": "function calculate(n) {\n    return n * 2;\n}",
        "TypeScript": "function calculate(n: number): number {\n    return n * 2;\n}",
        "C++": "#include <iostream>\nint main() {\n    std::cout << \"Hello\";\n    return 0;\n}",
        "Go": "package main\nimport \"fmt\"\nfunc main() {\n    fmt.Println(\"Hello\")\n}",
        "Rust": "fn main() {\n    println!(\"Hello\");\n}",
        "HTML": "<div class=\"container\">\n    <h1>Hello World</h1>\n</div>",
        "CSS": ".container {\n    color: red;\n    display: flex;\n}",
        "SQL": "SELECT id, name FROM users WHERE age > 20 GROUP BY id;",
        "C#": "using System;\nclass Program {\n    static void Main() {\n        Console.WriteLine(\"Hello\");\n    }\n}"
    }
    initial_placeholder = placeholder_codes.get(selected_lang_name, "Write your code here...")

    text_code = st.text_area(
        "리뷰를 진행할 소스코드를 붙여넣으십시오.",
        key=current_text_key,
        height=320,
        placeholder=initial_placeholder
    )

# Dynamic thread-polling checker (Runs continuously to update visual badges dynamically)
if st.session_state.review_running:
    if st.session_state.progress_dict:
        st.session_state.agent_states = st.session_state.progress_dict.copy()
        
    holder = st.session_state.result_holder
    if holder and not holder["done"]:
        time.sleep(0.3)
        st.rerun()
    else:
        st.session_state.review_running = False
        if holder and holder["error"]:
            st.error(f"❌ 분석 실행 도중 예외가 발생했습니다: {holder['error']}")
        elif holder and holder["result"]:
            st.session_state.review_result = holder["result"]
            st.success("🎉 모든 에이전트의 분석 및 피드백 도출이 안전하게 마쳤습니다!")
        st.session_state.result_holder = None
        st.session_state.progress_dict = {}
        st.rerun()

# Render results
if st.session_state.review_result is not None:
    res = st.session_state.review_result
    
    st.markdown("---")
    st.subheader("📊 에이전트 종합 리포트")
    
    # 1. Structural Summary (if present)
    if "summary" in res and res["summary"]:
        st.info(f"**📐 전체 구조 요약:** {res['summary']}")
    
    # 2. Key reviews grouping
    reviews = res.get("reviews", [])
    
    if not reviews:
        st.success("🟢 에이전트 분석 결과, 특이사항이나 잠재적 버그가 검출되지 않았습니다. 훌륭한 코드입니다!")
    else:
        st.markdown("### 🔍 상세 분석 리포트")
        
        # Severity filter / counters
        c_crit = sum(1 for r in reviews if r.get("severity") == "critical")
        c_warn = sum(1 for r in reviews if r.get("severity") == "warning")
        c_perf = sum(1 for r in reviews if r.get("severity") == "performance")
        c_info = sum(1 for r in reviews if r.get("severity") == "info")
        
        col_c1, col_c2, col_c3, col_c4 = st.columns(4)
        col_c1.metric("치명적 버그 (Critical)", f"{c_crit}건")
        col_c2.metric("잠재 위험 (Warning)", f"{c_warn}건")
        col_c3.metric("성능 비효율 (Performance)", f"{c_perf}건")
        col_c4.metric("품질/가독성 (Refactoring)", f"{c_info}건")
        st.markdown("")
        
        # Draw each review card
        for idx, r in enumerate(reviews):
            sev = r.get("severity", "info")
            agent = r.get("agent_source", "unknown")
            line = r.get("line", 0)
            title = r.get("title", "분석 피드백")
            desc = r.get("description", "")
            before_code = r.get("before", "")
            after_code = r.get("after", "")
            
            # Map severity classes and labels
            sev_class = "card-info"
            sev_label = "Refactoring"
            sev_badge_class = "badge-info"
            
            if sev == "critical":
                sev_class = "card-critical"
                sev_label = "Critical Bug"
                sev_badge_class = "badge-critical"
            elif sev == "warning":
                sev_class = "card-warning"
                sev_label = "Warning"
                sev_badge_class = "badge-warning"
            elif sev == "performance":
                sev_class = "card-performance"
                sev_label = "Performance"
                sev_badge_class = "badge-performance"
            
            agent_label = {
                "analyzer": "구조 분석",
                "bug_finder": "버그 탐지",
                "optimizer": "성능 최적화",
                "refactorer": "코드 리팩토러",
                "test_generator": "테스트 생성"
            }.get(agent, agent)
            
            # HTML Card block - Fixed inline contrast styles using CSS classes
            card_html = f"""
            <div class="result-card {sev_class}">
                <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:0.5rem;">
                    <div>
                        <span class="badge-severity {sev_badge_class}">{sev_label}</span>
                        <span class="badge-agent">🤖 {agent_label}</span>
                    </div>
                    <span class="card-line-number" style="font-size:0.8rem;">라인 번호: <strong>L{line if line > 0 else '전체'}</strong></span>
                </div>
                <h4 class="card-title" style="margin-top:0.25rem; margin-bottom:0.5rem;">{title}</h4>
                <p class="card-detail" style="font-size:0.9rem; margin-bottom:0.8rem; line-height:1.4;">{desc}</p>
            </div>
            """
            st.markdown(card_html, unsafe_allow_html=True)
            
            # Code diff layout (if both codes exist)
            if before_code.strip() or after_code.strip():
                col_d1, col_d2 = st.columns(2)
                with col_d1:
                    st.markdown("**기존 코드 (Before)**")
                    st.code(before_code, language=selected_lang_code)
                with col_d2:
                    st.markdown("**개선 제안 (After)**")
                    st.code(after_code, language=selected_lang_code)
                st.markdown("<div style='margin-bottom:1.5rem;'></div>", unsafe_allow_html=True)

    # 3. Unit Test code section (if generated)
    test_code = res.get("test_code", "")
    if test_code:
        st.markdown("---")
        st.subheader("🧪 자동 생성 단위 테스트 케이스 (`test_code`)")
        st.write(f"선택된 {selected_lang_name} 코드 로직을 즉각 검증할 수 있도록 AI 에이전트가 완성형 단위 테스트를 작성했습니다.")
        st.code(test_code, language=selected_lang_code)
        
        # Download button for convenience
        file_extension = {
            "python": "py", "java": "java", "javascript": "js", "typescript": "ts",
            "cpp": "cpp", "go": "go", "rust": "rs", "html": "html", "css": "css",
            "sql": "sql", "csharp": "cs"
        }.get(selected_lang_code, "txt")
        
        st.download_button(
            label=f"📥 test_review.{file_extension} 파일 다운로드",
            data=test_code,
            file_name=f"test_review.{file_extension}",
            mime="text/plain"
        )

# Display the preview of the code being submitted, with the button next to the label (Only if report has not been generated)
start_clicked = False
if st.session_state.review_result is None:
    if code_to_review.strip():
        st.markdown("---")
        col_label, col_btn_right = st.columns([5, 1])
        with col_label:
            st.markdown(f"<div style='margin-top: 10px; font-size: 1.1rem;'><strong>📝 리뷰할 코드 (언어: {selected_lang_name})</strong></div>", unsafe_allow_html=True)
        with col_btn_right:
            start_clicked = st.button("🚀 리뷰 시작", type="primary", use_container_width=True)
        
        st.code(code_to_review, language=selected_lang_code, line_numbers=True)
    else:
        st.info("💡 위의 입력창에 소스코드를 직접 입력하거나 파일을 업로드하시면 분석 준비가 완료됩니다.")

# Review Trigger Logic
if start_clicked:
    selected = ["analyzer", "bug_finder", "optimizer", "refactorer", "test_generator"]
    orch = Orchestrator()
    
    st.session_state.progress_dict = {
        "orchestrator": {"status": "대기", "detail": "-", "icon": "🔍"},
        "analyzer": {"status": "대기", "detail": "-", "icon": "📐"},
        "bug_finder": {"status": "대기", "detail": "-", "icon": "🐛"},
        "optimizer": {"status": "대기", "detail": "-", "icon": "⚡"},
        "refactorer": {"status": "대기", "detail": "-", "icon": "♻️"},
        "test_generator": {"status": "대기", "detail": "-", "icon": "🧪"}
    }
    st.session_state.agent_states = st.session_state.progress_dict.copy()
    
    st.session_state.reviewed_code = code_to_review
    st.session_state.review_running = True
    st.session_state.review_result = None
    st.session_state.result_holder = {"done": False, "result": None, "error": None}
    
    def run_async_in_thread(orchestrator_obj, code, active_agents, lang, prog_dict, result_container):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            res = loop.run_until_complete(
                orchestrator_obj.execute_all_reviews(
                    code_content=code,
                    selected_agents=active_agents,
                    language=lang,
                    progress_dict=prog_dict
                )
            )
            result_container["result"] = res
        except Exception as e:
            result_container["error"] = e
        finally:
            result_container["done"] = True
            loop.close()
            
    t = threading.Thread(
        target=run_async_in_thread,
        args=(
            orch,
            code_to_review,
            selected,
            selected_lang_code,
            st.session_state.progress_dict,
            st.session_state.result_holder
        )
    )
    t.start()
    st.rerun()
