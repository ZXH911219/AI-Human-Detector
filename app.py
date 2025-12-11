"""
AI 內容偵測器 - Streamlit 前端應用程式
"""
import streamlit as st
import plotly.graph_objects as go
from src.detector import load_detector
import logging

# 設定日誌
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ==================== 頁面配置 ====================
st.set_page_config(
    page_title="AI 內容偵測器",
    page_icon="🔍",
    layout="centered",
    initial_sidebar_state="expanded"
)

# 自訂 CSS 樣式
st.markdown("""
    <style>
        .main {
            padding-top: 2rem;
        }
        .stMetric {
            background-color: #f0f2f6;
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid #1f77b4;
        }
        .result-box {
            padding: 15px;
            border-radius: 8px;
            margin: 10px 0;
        }
        /* 指標卡片樣式 */
        [data-testid="metric-container"] {
            background-color: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
    </style>
""", unsafe_allow_html=True)

# ==================== 側邊欄配置 ====================
with st.sidebar:
    st.header("ℹ️ 關於本工具")
    st.markdown("""
    ### AI 內容偵測器
    
    **功能**：
    - 分析文本是否為 AI 生成內容
    - 提供詳細的機率分析
    - 視覺化儀表板展示
    
    **技術棧**：
    - 🤖 Model: RoBERTa-based OpenAI Detector
    - 🔧 Framework: Streamlit
    - 📊 Visualization: Plotly
    
    **使用建議**：
    - 輸入至少 50 字的文本以提高準確度
    - 結果僅供參考，不作為最終判定
    - 支援中文和英文文本
    
    ---
    
    ### 模型說明
    本工具採用**集合學習（Ensemble）** 策略，同時使用 3 個專門偵測 AI 生成內容的模型：
    
    **推薦使用**：`ensemble`（集合模型）
    - 組合 3 個模型的加權投票
    - 覆蓋 GPT-2、ChatGPT、Gemini 等多代 AI
    - 準確率：~88-95%（顯著提升）
    
    **替代方案**：`ai-classifier`
    - 模型：Hello-SimpleAI/chatgpt-detector-roberta
    - 優勢：針對現代 AI 優化
    - 準確率：~85-90%
    
    ---
    
    ### 限制條件
    - 最多支援 512 個字元的分析
    - 較短文本（<50字）準確度較低
    - 針對 GPT-2 等舊模型優化
    """)
    
    st.markdown("---")
    
    # 模型選擇
    st.subheader("⚙️ 模型設定")
    model_choice = st.selectbox(
        "選擇偵測模型",
        [
            "ensemble",
            "ai-classifier",
            "gpt-detector",
            "distilbert-classifier"
        ],
        help="選擇不同的預訓練模型進行分析\n\n• ensemble: 集合學習 (推薦，最高準確率)\n• ai-classifier: 最新 AI 偵測 (ChatGPT/Gemini)\n• gpt-detector: 傳統 GPT-2 偵測\n• distilbert-classifier: 快速輕量級"
    )

# ==================== 主頁面 ====================
st.title("🔍 AI 內容偵測器")
st.markdown("**AI Content Detector** - 智能判斷文本是否由 AI 生成")
st.markdown("---")

# ==================== 輸入區域 ====================
st.subheader("📝 輸入文章")

user_text = st.text_area(
    "請在此貼上文章...",
    height=200,
    placeholder="請輸入要分析的文章內容（英文或中文皆可）...",
    label_visibility="collapsed"
)

# 輸入提示
col1, col2 = st.columns([3, 1])
with col1:
    char_count = len(user_text)
    st.caption(f"📊 字元數: {char_count}/512 (建議至少 50 字)")
with col2:
    if char_count > 512:
        st.warning("⚠️ 超出長度")
    elif char_count >= 50:
        st.success("✅ 可分析")

# ==================== 分析按鈕 ====================
col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    analyze_button = st.button(
        "🚀 開始分析",
        use_container_width=True,
        type="primary"
    )

# ==================== 分析邏輯 ====================
if analyze_button:
    # 輸入驗證
    if not user_text.strip():
        st.error("❌ 請輸入文章內容後再進行分析")
        st.stop()
    
    if len(user_text) < 10:
        st.warning("⚠️ 文章過短，可能影響準確度，建議輸入至少 50 字")
    
    # 載入模型和執行分析
    try:
        with st.spinner("🔄 正在載入模型..."):
            detector = load_detector(model_choice)
        
        with st.spinner("🔄 正在分析文本..."):
            result = detector.predict(user_text)
        
        # ========== 分析成功 ==========
        st.success("✅ 分析完成！")
        st.markdown("---")
        
        # 指標顯示
        st.subheader("📊 分析結果概覽")
        
        metric_cols = st.columns(2)
        
        with metric_cols[0]:
            st.markdown(f"""
            <div style='background-color: white; padding: 20px; border-radius: 10px; border: 2px solid #ddd; text-align: center;'>
                <p style='color: #333; margin: 5px 0; font-size: 14px; font-weight: 600;'>👤 人類撰寫機率</p>
                <p style='color: #27ae60; margin: 10px 0; font-size: 32px; font-weight: bold;'>{result['human_percentage']:.2f}%</p>
            </div>
            """, unsafe_allow_html=True)
        
        with metric_cols[1]:
            st.markdown(f"""
            <div style='background-color: white; padding: 20px; border-radius: 10px; border: 2px solid #ddd; text-align: center;'>
                <p style='color: #333; margin: 5px 0; font-size: 14px; font-weight: 600;'>🤖 AI 生成機率</p>
                <p style='color: #e74c3c; margin: 10px 0; font-size: 32px; font-weight: bold;'>{result['ai_percentage']:.2f}%</p>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # ========== 儀表板圖表 ==========
        st.subheader("⏱️ AI 內容判定儀表")
        
        ai_percentage = result['ai_percentage']
        
        # 建立 Gauge Chart
        fig = go.Figure(data=[go.Indicator(
            mode="gauge+number",
            value=ai_percentage,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={
                'text': "AI 生成內容機率",
                'font': {'size': 20}
            },
            number={
                'suffix': "%",
                'font': {'size': 32, 'color': 'darkblue'},
                'valueformat': '.2f'
            },
            gauge={
                'axis': {
                    'range': [0, 100],
                    'tickwidth': 1,
                    'tickcolor': 'darkblue'
                },
                'bar': {
                    'color': 'darkblue',
                    'thickness': 0.7
                },
                'bgcolor': 'white',
                'borderwidth': 2,
                'bordercolor': '#cccccc',
                # 分段顏色設定：綠 → 黃 → 橙 → 紅
                'steps': [
                    {
                        'range': [0, 25],
                        'color': '#90EE90',  # 淺綠
                        'name': '確認人類'
                    },
                    {
                        'range': [25, 50],
                        'color': '#FFD700',  # 金黃
                        'name': '傾向人類'
                    },
                    {
                        'range': [50, 75],
                        'color': '#FFA500',  # 橙色
                        'name': '傾向 AI'
                    },
                    {
                        'range': [75, 100],
                        'color': '#FF6B6B',  # 紅色
                        'name': '確認 AI'
                    }
                ],
                # 閾值指示
                'threshold': {
                    'line': {'color': 'red', 'width': 3},
                    'thickness': 0.8,
                    'value': 50  # 50% 為分界線
                }
            }
        )])
        
        fig.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=70, b=20),
            paper_bgcolor='#f8f9fa',
            plot_bgcolor='white',
            font={'family': 'Arial, sans-serif', 'size': 12, 'color': '#333333'},
            title_font_size=16
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # ========== 詳細結果 ==========
        st.subheader("📋 詳細分析")
        
        # 結論顯示
        if ai_percentage >= 80:
            conclusion = "🔴 **極有可能是 AI 生成**"
            description = "文本特徵強烈符合 AI 生成模式，極低概率為人類撰寫。"
            bg_color = "#FFE5E5"
        elif ai_percentage >= 60:
            conclusion = "🟠 **較可能是 AI 生成**"
            description = "文本中存在較多 AI 生成的特徵，建議謹慎參考。"
            bg_color = "#FFF4E5"
        elif ai_percentage >= 40:
            conclusion = "🟡 **混合內容（難以判定）**"
            description = "文本特徵在人類撰寫和 AI 生成之間，可能為混合內容或邊界案例。"
            bg_color = "#FFFDE5"
        elif ai_percentage >= 20:
            conclusion = "🟢 **較可能是人類撰寫**"
            description = "文本大多符合人類撰寫特徵，但仍存在少許 AI 特徵。"
            bg_color = "#E5F5E5"
        else:
            conclusion = "🟢 **極有可能是人類撰寫**"
            description = "文本特徵強烈符合人類撰寫模式，極低概率為 AI 生成。"
            bg_color = "#E5FFE5"
        
        st.markdown(f"""
        <div style='background-color: {bg_color}; padding: 15px; border-radius: 8px; border-left: 4px solid #333;'>
            <h3>{conclusion}</h3>
            <p>{description}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # 信心度
        st.info(
            f"🎯 **模型信心度**: {result['confidence']:.2f}% "
            f"（模型對此判定的確信程度）"
        )
        
        # 詳細數據表
        st.markdown("**詳細分數：**")
        
        detail_cols = st.columns(3)
        with detail_cols[0]:
            st.markdown(f"""
            <div style='background-color: #e3f2fd; padding: 15px; border-radius: 8px; text-align: center; border-left: 4px solid #1976d2;'>
                <p style='color: #1565c0; margin: 5px 0; font-size: 12px;'>AI 分數</p>
                <p style='color: #0d47a1; margin: 5px 0; font-size: 20px; font-weight: bold;'>{result['ai_score']:.4f}</p>
            </div>
            """, unsafe_allow_html=True)
        with detail_cols[1]:
            st.markdown(f"""
            <div style='background-color: #e8f5e9; padding: 15px; border-radius: 8px; text-align: center; border-left: 4px solid #388e3c;'>
                <p style='color: #2e7d32; margin: 5px 0; font-size: 12px;'>人類分數</p>
                <p style='color: #1b5e20; margin: 5px 0; font-size: 20px; font-weight: bold;'>{result['human_score']:.4f}</p>
            </div>
            """, unsafe_allow_html=True)
        with detail_cols[2]:
            st.markdown(f"""
            <div style='background-color: #fff3e0; padding: 15px; border-radius: 8px; text-align: center; border-left: 4px solid #f57c00;'>
                <p style='color: #e65100; margin: 5px 0; font-size: 12px;'>信心度</p>
                <p style='color: #bf360c; margin: 5px 0; font-size: 20px; font-weight: bold;'>{result['confidence']:.2f}%</p>
            </div>
            """, unsafe_allow_html=True)
        
        # 如果是集合模型，顯示各模型的詳細結果
        if result.get('method') == '集合模型' and 'model_details' in result:
            st.markdown("---")
            st.markdown("**🔍 集合模型各模型詳細分析：**")
            
            model_cols = st.columns(len(result['model_details']))
            for i, model_info in enumerate(result['model_details']):
                with model_cols[i]:
                    st.markdown(f"""
                    <div style='background-color: #f5f5f5; padding: 12px; border-radius: 8px; border: 1px solid #ddd;'>
                        <p style='color: #333; margin: 3px 0; font-size: 11px; font-weight: bold;'>{model_info['model']}</p>
                        <p style='color: #666; margin: 5px 0; font-size: 10px;'>原始分數: {model_info['score']:.3f}</p>
                        <p style='color: #666; margin: 5px 0; font-size: 10px;'>權重: {model_info['weight']:.0%}</p>
                        <p style='color: #0066cc; margin: 5px 0; font-size: 12px; font-weight: bold;'>加權: {model_info['weighted_score']:.3f}</p>
                    </div>
                    """, unsafe_allow_html=True)
        
        # 建議
        st.markdown("---")
        st.markdown("**💡 使用建議：**")
        suggestion_text = """
        - ✅ 結果僅供參考，不作為最終判定依據
        - ✅ 短文本(<50字)可能準確度較低
        - ✅ 本模型針對英文內容優化，中文準確度可能降低
        - ✅ 新的 AI 模型（如 GPT-3.5+）可能不易被偵測
        """
        st.markdown(suggestion_text)
        
    except ValueError as e:
        st.error(f"❌ 輸入錯誤: {str(e)}")
    except RuntimeError as e:
        st.error(f"❌ 模型錯誤: {str(e)}")
        st.info("請嘗試重新整理頁面或切換模型")
    except Exception as e:
        st.error(f"❌ 分析過程出錯: {str(e)}")
        logger.error(f"分析失敗: {str(e)}", exc_info=True)

# ==================== 頁尾 ====================
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #888; font-size: 12px; padding: 20px 0;'>
    <p>🔬 Powered by Hugging Face Transformers & Streamlit</p>
    <p>Model: <code>roberta-base-openai-detector</code> | v1.0</p>
</div>
""", unsafe_allow_html=True)
