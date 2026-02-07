---
title: AI 魔法去字機
emoji: ✨
colorFrom: blue
colorTo: purple
sdk: gradio
sdk_version: "4.0.0"
app_file: app.py
pinned: false
---

# ✨ AI 魔法去字機

專業級圖像去字與修復工具，採用 PaddleOCR 與 LaMa 技術

## 🌟 功能特色

- 🎯 **智能文字偵測**：自動識別並去除圖片中的文字
- 🖌️ **精準狙擊模式**：手動標記固定位置（如浮水印）進行批次處理
- 📦 **批次處理**：一次處理多張圖片，自動打包下載
- 🎨 **AI 修復**：使用 LaMa 深度學習模型進行智能修補
- 📱 **響應式設計**：完美支援桌面與行動裝置

## 🚀 快速開始

### 本地運行

1. 安裝依賴：
```bash
pip install -r requirements.txt
```

2. 啟動應用：
```bash
python app.py
```

3. 開啟瀏覽器訪問：`http://localhost:7860`

### 雲端部署（Hugging Face Spaces）

本專案已針對 Hugging Face Spaces 優化，可直接部署。

## 📖 使用說明

1. **自動去字模式**：
   - 上傳圖片
   - 勾選「自動偵測並去除文字」
   - 調整修補力度
   - 點擊「開始批次處理」

2. **狙擊模式**（去除固定位置）：
   - 在左側編輯器上傳範例圖
   - 用紅色畫筆標記要去除的區域
   - 上傳要處理的圖片
   - 點擊「開始批次處理」

## 🛠️ 技術架構

- **文字偵測**：PaddleOCR
- **圖像修復**：LaMa Inpainting
- **前端介面**：Gradio
- **影像處理**：OpenCV, Pillow

## 📄 授權

MIT License
