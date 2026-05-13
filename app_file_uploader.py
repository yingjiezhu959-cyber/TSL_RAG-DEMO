import time

import streamlit as st

from knowledge_base import KnowledgeBaseService


st.set_page_config(
    page_title="知识库入库台",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_styles(show_pet: bool):
    pet_visibility = "block" if show_pet else "none"
    pet_padding = "9rem" if show_pet else "2rem"
    st.markdown(
        f"""
        <style>
        :root {{
            --paper: #fffaf2;
            --ink: #263238;
            --muted: #6d767e;
            --line: rgba(38, 50, 56, 0.12);
            --accent: #2f8f83;
            --accent-strong: #226e65;
            --accent-soft: #dff4ee;
            --sun: #ffd66e;
            --coral: #ff8f70;
        }}

        .stApp {{
            background:
                radial-gradient(circle at top right, rgba(255, 143, 112, 0.18), transparent 28rem),
                linear-gradient(135deg, #fffaf2 0%, #f8fbff 48%, #eef8f3 100%);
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
            max-width: 43rem;
            font-size: 1.02rem;
            line-height: 1.8;
        }}

        .flow-card {{
            position: relative;
            overflow: hidden;
            margin: 1rem 0 1.35rem;
            border: 1px solid var(--line);
            border-radius: 8px;
            background:
                linear-gradient(135deg, rgba(255, 255, 255, 0.94), rgba(255, 253, 247, 0.76)),
                radial-gradient(circle at 8% 14%, rgba(255, 214, 110, 0.35), transparent 6rem),
                radial-gradient(circle at 92% 10%, rgba(47, 143, 131, 0.14), transparent 7rem);
            box-shadow: 0 16px 36px rgba(47, 80, 74, 0.09);
        }}

        .flow-card::before {{
            content: "";
            position: absolute;
            left: 13%;
            right: 13%;
            top: 3.05rem;
            height: 2px;
            background: linear-gradient(90deg, transparent, rgba(47, 143, 131, 0.3), transparent);
        }}

        .step-row {{
            position: relative;
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 0;
        }}

        .step {{
            min-height: 142px;
            padding: 1.2rem 1.1rem 1rem;
            text-align: center;
        }}

        .step + .step {{
            border-left: 1px solid rgba(38, 50, 56, 0.08);
        }}

        .step-num {{
            display: inline-grid;
            place-items: center;
            width: 2.55rem;
            height: 2.55rem;
            margin-bottom: 0.72rem;
            border-radius: 50%;
            background: #ffffff;
            border: 1px solid rgba(47, 143, 131, 0.28);
            box-shadow: 0 8px 18px rgba(47, 80, 74, 0.08);
            color: var(--accent);
            font-weight: 800;
        }}

        .step strong {{
            display: block;
            margin-bottom: 0.35rem;
            color: var(--ink);
            font-size: 1rem;
        }}

        .step span {{
            display: block;
            color: var(--muted);
            font-size: 0.9rem;
            line-height: 1.65;
        }}

        .upload-area,
        .advice-area {{
            background: rgba(255, 255, 255, 0.58);
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: 1rem;
            box-shadow: 0 10px 24px rgba(47, 80, 74, 0.05);
        }}

        .section-title {{
            margin: 0 0 0.6rem;
            color: var(--ink);
            font-size: 1.12rem;
            font-weight: 800;
        }}

        .advice-list {{
            display: grid;
            gap: 0.68rem;
            margin-top: 0.7rem;
        }}

        .advice-item {{
            border-left: 3px solid var(--accent);
            padding: 0.62rem 0.75rem;
            background: rgba(223, 244, 238, 0.38);
            border-radius: 0 8px 8px 0;
            color: var(--ink);
            line-height: 1.65;
        }}

        div.stButton > button {{
            border-radius: 8px;
            border: 1px solid rgba(47, 143, 131, 0.28);
            background: #ffffff;
            color: var(--ink);
            min-height: 2.45rem;
        }}

        div.stButton > button[kind="primary"] {{
            background: var(--accent);
            color: #ffffff;
            border-color: var(--accent);
        }}

        div.stButton > button:hover {{
            border-color: var(--accent);
            color: var(--accent);
        }}

        div.stButton > button[kind="primary"]:hover {{
            background: var(--accent-strong);
            color: #ffffff;
        }}

        [data-testid="stFileUploader"] section {{
            background: rgba(255, 255, 255, 0.78);
            border: 1px dashed rgba(47, 143, 131, 0.42);
            border-radius: 8px;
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

        @media (max-width: 1180px) {{
            .block-container {{
                padding-left: 1rem;
                padding-right: 1rem;
            }}

            .desktop-pet {{
                display: none;
            }}
        }}

        @media (max-width: 760px) {{
            .step-row {{
                grid-template-columns: 1fr;
            }}

            .flow-card::before {{
                display: none;
            }}

            .step {{
                min-height: 0;
                text-align: left;
                display: grid;
                grid-template-columns: auto 1fr;
                column-gap: 0.85rem;
                align-items: start;
            }}

            .step + .step {{
                border-left: 0;
                border-top: 1px solid rgba(38, 50, 56, 0.08);
            }}

            .step-num {{
                margin-bottom: 0;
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
            <div class="pet-bubble">新资料来啦，我会帮你放好。</div>
            <div class="pet-ear left"></div>
            <div class="pet-ear right"></div>
            <div class="pet-body">
                <div class="pet-eye left"></div>
                <div class="pet-eye right"></div>
                <div class="pet-cheek left"></div>
                <div class="pet-cheek right"></div>
                <div class="pet-mouth"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def read_uploaded_text(uploaded_file):
    raw = uploaded_file.getvalue()
    for encoding in ("utf-8", "gbk"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="ignore")


with st.sidebar:
    st.markdown("### 入库设置")
    show_pet = st.toggle("显示桌宠", value=True)
    st.caption("这是原创的陪伴型小助手形象，可随时关闭。")

    st.divider()
    st.markdown("### 支持格式")
    st.write("`.txt` 文本文件")
    st.write("自动按内容 MD5 去重")
    st.write("长文本会按配置切分后入库")


inject_styles(show_pet)
render_pet()

st.markdown(
    """
    <section class="hero">
        <h1>知识库入库台</h1>
        <p>把课程笔记、TSL 示例、官方文档摘录等 TXT 资料批量写入本地向量库，让问答助手优先依据你的资料回答。</p>
    </section>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="flow-card">
        <div class="step-row">
            <div class="step">
                <div class="step-num">1</div>
                <div><strong>选择文件</strong><span>一次上传多个 TXT 文件，按主题整理会更清楚。</span></div>
            </div>
            <div class="step">
                <div class="step-num">2</div>
                <div><strong>自动处理</strong><span>读取文本、检查重复、切分并向量化。</span></div>
            </div>
            <div class="step">
                <div class="step-num">3</div>
                <div><strong>写入知识库</strong><span>完成后即可在问答页检索使用。</span></div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

left, right = st.columns([2, 1], gap="large")

with left:
    st.markdown('<div class="section-title">上传知识库 TXT 文件</div>', unsafe_allow_html=True)
    uploader_files = st.file_uploader(
        "上传知识库 TXT 文件",
        type=["txt"],
        accept_multiple_files=True,
        label_visibility="collapsed",
        help="建议按主题拆分文件，例如课程概念、TSL 代码示例、错误写法对照表。",
    )

    if uploader_files:
        total_size = sum(file.size for file in uploader_files) / 1024
        st.info(f"已选择 {len(uploader_files)} 个文件，总大小 {total_size:.2f} KB。")

        file_rows = [
            {
                "文件名": file.name,
                "类型": file.type or "text/plain",
                "大小 KB": round(file.size / 1024, 2),
            }
            for file in uploader_files
        ]
        st.dataframe(file_rows, hide_index=True, use_container_width=True)

        if st.button("开始批量入库", type="primary", use_container_width=True):
            if "service" not in st.session_state:
                with st.spinner("正在连接知识库服务..."):
                    st.session_state["service"] = KnowledgeBaseService()

            success_count = 0
            skipped_count = 0
            fail_count = 0
            progress_bar = st.progress(0)
            result_box = st.container()

            for idx, uploader_file in enumerate(uploader_files):
                file_name = uploader_file.name

                try:
                    text = read_uploaded_text(uploader_file)

                    with st.spinner(f"正在处理 {file_name}..."):
                        result = st.session_state["service"].upload_by_str(text, file_name)

                    if "跳过" in result:
                        skipped_count += 1
                        result_box.warning(f"{file_name}：{result}")
                    else:
                        success_count += 1
                        result_box.success(f"{file_name}：{result}")

                except Exception as e:
                    fail_count += 1
                    result_box.error(f"{file_name}：入库失败，{e}")

                progress_bar.progress((idx + 1) / len(uploader_files))
                time.sleep(0.15)

            st.success(
                f"批量入库完成：成功 {success_count} 个，跳过 {skipped_count} 个，失败 {fail_count} 个。"
            )
    else:
        st.caption("等待上传文件。")

with right:
    st.markdown(
        """
        <section class="advice-area">
            <h2 class="section-title">入库建议</h2>
            <div class="advice-list">
                <div class="advice-item">把概念资料和代码示例分主题保存，检索效果通常更稳定。</div>
                <div class="advice-item">文件内容尽量保留标题、来源和任务背景。</div>
                <div class="advice-item">如果资料重复，系统会根据文本 MD5 自动跳过。</div>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
