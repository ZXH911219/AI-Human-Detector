# 🔍 AI 內容偵測器 (AI Content Detector)

一個基於深度學習的 AI 生成內容自動偵測應用程式。使用 Hugging Face 預訓練模型和 Streamlit 框架，提供簡潔易用的網頁介面。

## ✨ 功能特性

- 🤖 **智能偵測**：使用 RoBERTa-based OpenAI Detector 模型
- 📊 **視覺化儀表板**：直觀的 Gauge Chart 圖表展示
- 🎨 **友善介面**：Streamlit 構建的現代化 UI
- ⚡ **快速分析**：支援實時文本分析
- 🌍 **多語言支援**：支援英文和中文
- 📈 **詳細結果**：提供機率、信心度等多維度分析

## 📋 需求規格

- Python 3.8+
- 4GB+ RAM（推薦 8GB+）
- 網際網路連線（首次載入模型需下載）

## 🚀 快速開始

### 1️⃣ 建立虛擬環境

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 2️⃣ 安裝依賴套件

```bash
pip install -r requirements.txt
```

首次安裝可能需要 5-10 分鐘，因為需要下載深度學習模型（約 1.2GB）。

### 3️⃣ 啟動應用程式

```bash
streamlit run app.py
```

應用程式會自動在預設瀏覽器開啟，通常地址為：
```
http://localhost:8501
```

## 📁 專案結構

```
ai-content-detector/
├── src/
│   ├── __init__.py              # 包初始化
│   └── detector.py              # 核心偵測邏輯模組
├── app.py                       # Streamlit 主應用程式
├── requirements.txt             # Python 依賴清單
├── README.md                    # 本檔案
└── .gitignore                   # Git 忽略設定
```

### 檔案說明

| 檔案 | 說明 |
|------|------|
| `app.py` | Streamlit 主程式，包含 UI 邏輯和交互 |
| `src/detector.py` | AI 偵測核心類別，處理模型載入和預測 |
| `requirements.txt` | 所有 Python 套件依賴版本 |
| `README.md` | 專案文件（你正在看這個） |

## 🔧 使用指南

### 基本操作

1. **輸入文本**：在文字框中貼上要分析的文章
2. **點擊分析**：按下「🚀 開始分析」按鈕
3. **查看結果**：
   - 📊 上方顯示 AI 和人類機率
   - ⏱️ 中間的儀表板視覺化結果
   - 📋 下方顯示詳細分析和建議

### 側邊欄功能

- 📖 了解工具功能和技術棧
- ⚙️ 選擇不同的預訓練模型
- ℹ️ 查看模型說明和限制條件

## 🤖 模型資訊

### 當前使用模型

**roberta-base-openai-detector**
- 🎯 用途：偵測 GPT-2 生成的文本
- 📊 準確率：~95%（標準測試集）
- 📏 最大輸入長度：512 字元
- 🔄 預訓練資料：OpenAI WebText

### 可選模型

```python
"openai-detector"           # 推薦，最準確
"distilbert-classifier"     # 快速，輕量級
"bert-classifier"           # 準確但較慢
```

## ⚙️ 配置說明

### 修改模型

編輯 `src/detector.py` 中的 `MODEL_MAP` 字典：

```python
MODEL_MAP = {
    "your-model": "huggingface-model-path",
    # ...
}
```

### 調整文本長度限制

在 `src/detector.py` 的 `predict` 方法中修改：

```python
truncated_text = text[:512]  # 改為需要的長度
```

### 更改預設模型

在 `app.py` 中修改：

```python
detector = load_detector("your-model")
```

## 📊 結果解釋

### 儀表板顏色區間

| 範圍 | 顏色 | 判定 |
|------|------|------|
| 0-25% | 🟢 綠 | 確認人類撰寫 |
| 25-50% | 🟡 黃 | 傾向人類撰寫 |
| 50-75% | 🟠 橙 | 傾向 AI 生成 |
| 75-100% | 🔴 紅 | 確認 AI 生成 |

### 信心度

- **90-100%**：模型非常確定
- **70-90%**：模型相當確定
- **50-70%**：模型中等確定
- **<50%**：結果不可靠

## ⚠️ 限制條件

1. **長度限制**：最多支援 512 個字元
   - 超出部分會被截斷
   - 過短文本（<50字）準確度較低

2. **模型限制**：
   - 針對 GPT-2 等舊模型優化
   - 對 GPT-3.5+ 可能效果不佳
   - 中文準確度低於英文

3. **內容限制**：
   - 不支援程式碼分析
   - 數據表格準確度低
   - 純URL列表無法分析

## 🔧 常見問題

### Q: 應用程式無法啟動？
A: 確認已正確安裝所有依賴：
```bash
pip install -r requirements.txt --upgrade
streamlit run app.py
```

### Q: 模型下載失敗？
A: 確認網路連線，Hugging Face 模型首次下載約 1.2GB：
```bash
pip install transformers --upgrade
```

### Q: 分析結果不準確？
A: 
- 確保輸入至少 50 字
- 使用英文內容會更準確
- 嘗試切換不同模型

### Q: 如何加速分析？
A: 
- 啟用 GPU（需要 CUDA）
- 使用輕量級模型（distilbert）
- 減少文本長度

## 🚀 性能最佳化

### 啟用 GPU 加速（可選）

修改 `src/detector.py`：

```python
# 改為 device=0 (第一個 GPU)
self.classifier = pipeline(
    "text-classification",
    model=model_path,
    device=0  # 啟用 GPU
)
```

### 模型快取

首次運行會下載模型到：
- Windows: `C:\Users\<username>\.cache\huggingface`
- macOS/Linux: `~/.cache/huggingface`

後續運行會直接使用快取，無需重新下載。

## 📈 監控日誌

應用程式會輸出分析日誌到控制台：

```
INFO:src.detector:正在載入模型: roberta-base-openai-detector
INFO:src.detector:模型載入成功
INFO:src.detector:分析文本長度: 256
INFO:src.detector:預測結果: {...}
```

## 🤝 貢獻指南

歡迎提交 Issues 和 Pull Requests！

### 開發流程

1. Fork 本專案
2. 建立功能分支：`git checkout -b feature/amazing-feature`
3. 提交變更：`git commit -m 'Add amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 開啟 Pull Request

## 📝 更新日誌

### v1.0.0 (2024-01-XX)
- ✅ 初始版本發佈
- ✅ 完成核心偵測功能
- ✅ 實現 Streamlit UI
- ✅ 加入視覺化儀表板
- ✅ 撰寫完整文件

## 📄 授權

本專案採用 MIT License - 詳見 [LICENSE](LICENSE) 檔案

## 👨‍💻 作者

**AI Team**
- GitHub: [your-github-profile]
- Email: [your-email@example.com]

## 🙏 致謝

- Hugging Face 團隊 - 提供預訓練模型
- Streamlit 團隊 - 提供優秀的應用框架
- OpenAI - RoBERTa 模型開發

## 📞 聯繫方式

如有任何問題或建議，歡迎通過以下方式聯絡：

- 📧 Email: your-email@example.com
- 💬 GitHub Issues: [Report Bug](../../issues)
- 🌐 網站: [your-website.com]

---

**⭐ 如果這個專案對你有幫助，請給我們一個 Star！**
