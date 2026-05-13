from rag import RagService
import streamlit as st
import config_data as config


st.set_page_config(
    page_title="TSL 问答助手",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_styles(show_pet: bool):
    pet_visibility = "block" if show_pet else "none"
    pet_padding = "8.5rem" if show_pet else "2rem"
    st.markdown(
        f"""
        <style>
        :root {{
            --paper: #fffaf2;
            --ink: #263238;
            --muted: #6d767e;
            --line: rgba(38, 50, 56, 0.12);
            --accent: #2f8f83;
            --accent-soft: #dff4ee;
            --sun: #ffd66e;
            --coral: #ff8f70;
        }}

        .stApp {{
            background:
                radial-gradient(circle at top left, rgba(255, 214, 110, 0.22), transparent 30rem),
                linear-gradient(135deg, #fffaf2 0%, #f8fbff 42%, #eef8f3 100%);
            color: var(--ink);
        }}

        .block-container {{
            max-width: 980px;
            padding-left: 2rem;
            padding-right: {pet_padding};
        }}

        [data-testid="stHeader"] {{
            background: transparent;
        }}

        [data-testid="stSidebar"] > div:first-child {{
            background: rgba(255, 250, 242, 0.92);
            border-right: 1px solid var(--line);
        }}

        .hero {{
            border-bottom: 1px solid var(--line);
            padding: 1.55rem 0 1.15rem;
            margin-bottom: 1rem;
            text-align: center;
        }}

        .hero h1 {{
            margin: 0;
            color: var(--ink);
            font-family: "LXGW WenKai", "STKaiti", "KaiTi", "Microsoft YaHei", "PingFang SC", sans-serif;
            font-size: clamp(2.35rem, 6vw, 4.4rem);
            font-weight: 800;
            line-height: 1.08;
            letter-spacing: 0;
            text-shadow: 0 3px 0 rgba(255, 214, 110, 0.45);
        }}

        .hero p {{
            margin: 0.8rem auto 0;
            color: var(--muted);
            max-width: 42rem;
            font-size: 1.02rem;
            line-height: 1.8;
        }}

        .metric-row {{
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 0.85rem;
            margin: 1rem 0 1.35rem;
        }}

        .soft-tile {{
            position: relative;
            min-height: 128px;
            overflow: hidden;
            background:
                linear-gradient(180deg, rgba(255, 255, 255, 0.92), rgba(255, 253, 247, 0.78)),
                radial-gradient(circle at 84% 18%, rgba(255, 214, 110, 0.36), transparent 4rem);
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: 1rem 1rem 0.95rem;
            box-shadow: 0 12px 28px rgba(47, 80, 74, 0.08);
            transition: transform 160ms ease, box-shadow 160ms ease, border-color 160ms ease;
        }}

        .soft-tile:hover {{
            transform: translateY(-2px);
            border-color: rgba(47, 143, 131, 0.38);
            box-shadow: 0 16px 36px rgba(47, 80, 74, 0.12);
        }}

        .soft-tile::before {{
            content: attr(data-icon);
            display: grid;
            place-items: center;
            width: 2.25rem;
            height: 2.25rem;
            margin-bottom: 0.75rem;
            border-radius: 8px;
            background: var(--accent-soft);
            color: var(--accent);
            font-size: 1.15rem;
            font-weight: 800;
        }}

        .soft-tile strong {{
            display: block;
            color: var(--ink);
            font-size: 1.02rem;
            margin-bottom: 0.35rem;
        }}

        .soft-tile span {{
            color: var(--muted);
            font-size: 0.9rem;
            line-height: 1.65;
        }}

        .chat-shell {{
            background: rgba(255, 255, 255, 0.5);
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: 1rem;
        }}

        [data-testid="stChatMessage"] {{
            border-radius: 8px;
            border: 1px solid rgba(38, 50, 56, 0.08);
            box-shadow: 0 8px 22px rgba(31, 50, 45, 0.05);
        }}

        [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {{
            background: rgba(223, 244, 238, 0.52);
        }}

        [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {{
            background: rgba(255, 255, 255, 0.82);
        }}

        .stChatInput {{
            background: rgba(255, 250, 242, 0.9);
            border-top: 1px solid var(--line);
        }}

        [data-testid="stChatInput"] {{
            max-width: 980px;
            margin: 0 auto;
            padding-left: 1rem;
            padding-right: 1rem;
        }}

        div.stButton > button {{
            border-radius: 8px;
            border: 1px solid rgba(47, 143, 131, 0.28);
            background: #ffffff;
            color: var(--ink);
            min-height: 2.45rem;
        }}

        div.stButton > button:hover {{
            border-color: var(--accent);
            color: var(--accent);
        }}

        .desktop-pet {{
            display: {pet_visibility};
            position: fixed;
            right: 1rem;
            top: 12.5rem;
            z-index: 30;
            width: 112px;
            height: 128px;
            filter: drop-shadow(0 12px 18px rgba(49, 69, 64, 0.18));
            animation: floaty 4s ease-in-out infinite;
            pointer-events: none;
        }}

        .pet-body {{
            position: absolute;
            left: 18px;
            top: 30px;
            width: 78px;
            height: 82px;
            background: #fffdf7;
            border: 3px solid #38424a;
            border-radius: 46% 46% 42% 42%;
        }}

        .pet-ear {{
            position: absolute;
            width: 30px;
            height: 32px;
            top: 16px;
            background: #fffdf7;
            border: 3px solid #38424a;
            border-radius: 50% 50% 42% 42%;
        }}

        .pet-ear.left {{ left: 21px; transform: rotate(-18deg); }}
        .pet-ear.right {{ right: 21px; transform: rotate(18deg); }}

        .pet-face {{
            position: absolute;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
        }}

        .pet-eye {{
            position: absolute;
            top: 35px;
            width: 8px;
            height: 11px;
            background: #263238;
            border-radius: 50%;
        }}

        .pet-eye.left {{ left: 23px; }}
        .pet-eye.right {{ right: 23px; }}

        .pet-cheek {{
            position: absolute;
            top: 51px;
            width: 14px;
            height: 8px;
            background: #ffb7a8;
            border-radius: 50%;
            opacity: 0.9;
        }}

        .pet-cheek.left {{ left: 12px; }}
        .pet-cheek.right {{ right: 12px; }}

        .pet-mouth {{
            position: absolute;
            left: 35px;
            top: 53px;
            width: 10px;
            height: 7px;
            border-bottom: 3px solid #263238;
            border-radius: 0 0 12px 12px;
        }}

        .pet-bubble {{
            position: absolute;
            right: 74px;
            top: 2px;
            width: 92px;
            padding: 0.48rem 0.6rem;
            background: #ffffff;
            border: 1px solid var(--line);
            border-radius: 8px;
            color: var(--ink);
            font-size: 0.78rem;
            line-height: 1.35;
        }}

        @keyframes floaty {{
            0%, 100% {{ transform: translateY(0); }}
            50% {{ transform: translateY(-9px); }}
        }}

        @media (max-width: 760px) {{
            .block-container {{
                padding-left: 1rem;
                padding-right: 1rem;
            }}

            .metric-row {{
                grid-template-columns: 1fr;
            }}

            .desktop-pet {{
                display: none;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_pet():
    st.markdown(
        """
        <div class="desktop-pet" aria-hidden="true">
            <div class="pet-bubble">检索资料中，保持可爱但严谨。</div>
            <div class="pet-ear left"></div>
            <div class="pet-ear right"></div>
            <div class="pet-body">
                <div class="pet-face">
                    <div class="pet-eye left"></div>
                    <div class="pet-eye right"></div>
                    <div class="pet-cheek left"></div>
                    <div class="pet-cheek right"></div>
                    <div class="pet-mouth"></div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


with st.sidebar:
    st.markdown("### 工作台")
    show_pet = st.toggle("显示桌宠", value=True)
    st.caption("这是原创的陪伴型小助手形象，可随时关闭。")

    st.divider()
    st.markdown("### 当前配置")
    st.write(f"向量库：`{config.persist_directory}`")
    st.write(f"Embedding：`{config.embedding_model_name}`")
    st.write(f"Chat：`{config.chat_model_name}`")

    st.divider()
    if st.button("清空当前对话", use_container_width=True):
        st.session_state["message"] = [
            {
                "role": "assistant",
                "content": "你好，我是 TSL 问答助手。你可以问课程概念、TSL 代码、行情/财务 SQL，或者让我检查一段代码。",
            }
        ]
        st.rerun()


inject_styles(show_pet)
render_pet()

st.markdown(
    """
    <section class="hero">
        <h1>TSL 问答助手</h1>
        <p>面向量化投资课程与 TinySoft TSL 编程的 RAG 助手。它会先检索本地知识库，再给出课程解释、代码建议和作业风格参考。</p>
    </section>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="metric-row">
        <div class="soft-tile" data-icon="学"><strong>课程助教</strong><span>解释因子、回归、复权、行情与财务数据，把抽象概念讲成可操作的思路。</span></div>
        <div class="soft-tile" data-icon="码"><strong>代码助手</strong><span>生成、检查和改写 TinySoft TSL 代码，贴近作业示例风格。</span></div>
        <div class="soft-tile" data-icon="库"><strong>本地知识库</strong><span>优先依据已入库资料回答，保留来源感，降低胡编概率。</span></div>
    </div>
    """,
    unsafe_allow_html=True,
)

if "message" not in st.session_state:
    st.session_state["message"] = [
        {
            "role": "assistant",
            "content": "你好，我是 TSL 问答助手。你可以问课程概念、TSL 代码、行情/财务 SQL，或者让我检查一段代码。",
        }
    ]

with st.container():
    st.markdown('<div class="chat-shell">', unsafe_allow_html=True)
    for message in st.session_state["message"]:
        st.chat_message(message["role"]).write(message["content"])
    st.markdown("</div>", unsafe_allow_html=True)

prompt = st.chat_input("输入你的问题，例如：帮我写一个取沪深300成分股行情的 TSL 函数")

if prompt:
    st.chat_message("user").write(prompt)
    st.session_state["message"].append({"role": "user", "content": prompt})

    ai_res_list = []
    with st.chat_message("assistant"):
        status_placeholder = st.empty()
        status_placeholder.write("检索资料中，请您稍等~")

        with st.spinner("正在检索知识库并生成回答..."):
            if "rag" not in st.session_state:
                st.session_state["rag"] = RagService()

            res_stream = st.session_state["rag"].chain.stream({"input": prompt}, config.session_config)

            def capture(generator, cache_list):
                for chunk in generator:
                    cache_list.append(chunk)
                    yield chunk

            status_placeholder.empty()
            st.write_stream(capture(res_stream, ai_res_list))

    st.session_state["message"].append({"role": "assistant", "content": "".join(ai_res_list)})
