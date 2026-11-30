# 專案指示

## 專案卡片手動更新規範

當需要新增專案或手動更新專案卡片（包含標題、徽章、日期、標籤、簡介、彈窗詳細內容或圖片）時，**絕對不要**直接在 `index.html` 與 `assets/js/main.js` 的動態標記區間內進行手動編輯。請務必遵循以下規範：

### 1. 優先修改 [scripts/update_portfolio.py](scripts/update_portfolio.py)

你必須修改該腳本的以下兩個位置：

*   **`METADATA_OVERRIDES` 字典**：
    *   新增或修改專案的鍵值（Key 為專案名稱）。
    *   欄位包含：
        *   `title`：中文化標題。
        *   `category`：`"personal"` 或 `"academic"`（決定卡片分類與篩選）。
        *   `badge`：`"個人專案"`、`"學校專案 · 期末"` 或 `"學校專案 · 作業"`（決定徽章文字，亦用於分類還原）。
        *   `featured`：選填布林；設為 `True` 時顯示「★ 精選」徽章並寫入 `data-featured="true"`。
        *   `date`：日期字串，格式 `YYYY-MM`（建議填寫；省略時原創專案取 GitHub `createdAt`，fork 專案取本人首次 commit 日期，查不到會 `raise ValueError`）。
        *   `topics`：專案應用類型列表（顯示於卡片並寫入 `data-topics`，須遵守下方「標籤節制規範」）。
        *   `tech`：程式語言 / 框架列表（顯示於卡片並寫入 `data-tech`，須遵守下方「標籤節制規範」）。
        *   **不要手動新增 `tags` 欄位**：該欄位已廢除，腳本產生 `assets/js/main.js` 時會自動合併 `topics + tech`。
        *   `meta`：Markdown 版標籤描述；`meta_html`：HTML 版標籤描述（彈窗使用，優先於 `meta`）。
        *   `desc`：短描述；`desc_html`：短描述 HTML 版（卡片使用，優先於 `desc`）。
        *   `longDesc`：彈窗詳細內容，可使用 HTML 標籤如 `<ul>` 與 `<li>`。
*   **`MOCK_DATA` 陣列**（本地無 Token 時的資料來源）：
    *   在對應類別的 `nodes` 列表中新增專案字典物件。四個類別名稱為：`"Side Projects"`（slug `side-projects`）、`"Browser Extension"`（slug `browser-extension`）、`"Academic Final Projects"`（slug `ug-final-projects`）、`"Academic Coursework"`（slug `ug-homeworks`）。
    *   屬於 `Browser Extension` 清單的專案會自動判定 `data-extension="true"` 與「瀏覽器插件」徽章，不需在 `METADATA_OVERRIDES` 另外標記。
    *   格式範例：`{"name": "專案名稱", "url": "GitHub連結", "description": None, "primaryLanguage": {"name": "主語言"}}`。
*   **不需修改過濾條件**：若某類清單為空，`main()` 會自動依 `METADATA_OVERRIDES` 的 `category` 與 `badge` 欄位還原該類專案，因此只要上述兩處正確即可。

### 2. 標籤節制規範（嚴禁隨意擴增篩選標籤）

為避免側邊欄分面篩選（facet）標籤數量失控膨脹，新增或更新專案時**必須嚴格遵守**：

*   **專案應用類型（`topics`，每專案 ≤ 2 個）**：
    *   **嚴禁自行發明新分類**，僅可從既定 12 個詞彙挑選（與 `scripts/update_portfolio.py` 的 `ALLOWED_TOPICS` 一致）：
        `網頁應用`、`桌面應用`、`瀏覽器擴充`、`爬蟲自動化`、`機器人 / Bot`、`AI / LLM`、`資料視覺化`、`演算法 / 數學`、`硬體 / 底層`、`DevOps`、`軟體工程`、`多媒體工具`。
    *   若現有 12 個詞彙確實無法涵蓋，必須先徵詢使用者同意再新增，並同步更新 `AGENTS.md` 與 `scripts/update_portfolio.py` 的 `ALLOWED_TOPICS`。
*   **程式語言 / 框架（`tech`，每專案 ≤ 3 個）**：
    *   組成原則：主語言 ＋ 核心框架 ＋ 至多 1 個關鍵套件 / API。
    *   **優先沿用 `METADATA_OVERRIDES` 既有標籤名稱與大小寫**（例如已有 `Web Ext`、`LINE Bot API`、`Plotly.js`，勿另造 `Chrome Extension`、`Line Bot`、`PlotlyJS` 等重複詞）。
    *   **禁止將次要工具、標準庫或僅出現一次的輔助套件塞進 `tech`**（次要技術細節改寫進 `meta_html` 或 `longDesc`）；僅在該語言或核心框架屬專案主體且既有標籤不存在時才新增。

### 3. 執行更新腳本

修改完成後，在工作目錄下執行以下指令以自動重新編譯與部署所有靜態檔案：

```bash
python scripts/update_portfolio.py
```

#### 資料來源行為

*   有設定環境變數 `GH_TOKEN` 或 `GITHUB_TOKEN` 時：從 GitHub GraphQL API 抓取使用者 Lists；若抓取失敗自動切換 Mock 模式。
*   無 Token 時：直接使用 `MOCK_DATA`。

#### 腳本自動更新的檔案與區間

*   [index.html](index.html)：
    *   `<!-- START_PROJECTS_LIST -->` ～ `<!-- END_PROJECTS_LIST -->`：專案卡片 HTML。
    *   `<!-- START_LAST_MANUAL_UPDATE -->` ～ `<!-- END_LAST_MANUAL_UPDATE -->`：最後手動提交日期（由 `git log` 取得，排除含 "Auto-update" 的提交）。
    *   `<!-- START_LAST_AUTO_UPDATE -->` ～ `<!-- END_LAST_AUTO_UPDATE -->`：本次執行日期。
*   [assets/js/main.js](assets/js/main.js)：
    *   `// START_PROJECTS_DATA` ～ `// END_PROJECTS_DATA`：彈窗資料陣列 `projects`。

### 4. 圖片與 URL 規則

*   **圖片**：將 `assets/img/portfolio/{專案名稱}.png` 放入對應路徑（檔名須與 `METADATA_OVERRIDES` 的 Key 相同）；若檔案不存在，卡片自動 fallback 為 `./assets/img/portfolio/default.svg`。
*   **URL**：學校專案（期末與作業）的 URL 會被腳本強制改寫為 `https://github.com/tsz7250/undergrad-archive/tree/main/{專案名稱}`；個人專案為 `https://github.com/tsz7250/{專案名稱}`。
