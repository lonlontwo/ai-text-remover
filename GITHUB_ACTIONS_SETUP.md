# GitHub Actions 防休眠設定指南

## 🎯 目的
使用 GitHub Actions 定期訪問 Hugging Face Space，防止因閒置而休眠。

## 📋 設定步驟

### 方法 1：在現有 GitHub 倉庫中設定

1. **創建 GitHub 倉庫**（如果還沒有）：
   - 前往 https://github.com/new
   - 倉庫名稱：`ai-text-remover`
   - 設為 Public 或 Private 都可以
   - 點擊 "Create repository"

2. **推送代碼到 GitHub**：
   ```bash
   cd d:\去除圖片文字AI套件開發\LocalTextRemover
   git remote add origin https://github.com/YOUR_USERNAME/ai-text-remover.git
   git branch -M main
   git push -u origin main
   ```

3. **啟用 GitHub Actions**：
   - 前往倉庫的 "Actions" 標籤
   - 如果看到 "Keep Hugging Face Space Alive" 工作流程，點擊啟用
   - 完成！

### 方法 2：手動在 GitHub 網頁上創建

1. 在 GitHub 倉庫中創建檔案：`.github/workflows/keep-alive.yml`
2. 複製 `keep-alive.yml` 的內容
3. 提交變更

## ⏰ 執行頻率

- **預設**：每 12 小時執行一次（UTC 0:00 和 12:00）
- **可自訂**：修改 `cron` 表達式

### Cron 表達式範例：
- `0 */6 * * *` - 每 6 小時
- `0 */4 * * *` - 每 4 小時
- `0 0 * * *` - 每天一次

## 🔍 查看執行狀態

1. 前往 GitHub 倉庫的 "Actions" 標籤
2. 查看 "Keep Hugging Face Space Alive" 工作流程
3. 可以手動點擊 "Run workflow" 立即測試

## ✅ 優點

- 完全免費
- 自動執行
- 可靠穩定
- 可查看執行歷史

## 📝 注意事項

- GitHub Actions 有免費額度限制（每月 2000 分鐘）
- 此工作流程每次執行約 10 秒，完全足夠使用
- 確保倉庫的 Actions 功能已啟用
