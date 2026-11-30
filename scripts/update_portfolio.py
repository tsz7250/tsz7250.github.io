import os
import sys
import json
import requests
import subprocess

# ---------------------------------------------------------
# 0. 標籤詞彙表（新增專案時優先沿用，避免 facet 標籤數量爆炸）
# ---------------------------------------------------------
# 應用類型 topics（每專案 ≤ 2 個），新增詞彙須先徵詢使用者並同步更新 AGENTS.md
ALLOWED_TOPICS = (
    "網頁應用",
    "桌面應用",
    "瀏覽器擴充",
    "爬蟲自動化",
    "機器人 / Bot",
    "AI / LLM",
    "資料視覺化",
    "演算法 / 數學",
    "硬體 / 底層",
    "DevOps",
    "軟體工程",
    "多媒體工具",
)
# 技術 tech（每專案 ≤ 3 個）：主語言 + 核心框架 + 至多一個關鍵套件 / API
#   新專案優先選既有標籤；只出現一次的標籤應檢討是否併入既有類型。
# 「精選」為手動標記：在專案加上 "featured": True。
# 「瀏覽器插件」為 GitHub List 成員自動判定（List 名稱 Browser Extension，
#   slug: browser-extension），不需在 overrides 標記。
# "tags" 欄位已廢除，產生時自動 = topics + tech。

# ---------------------------------------------------------
# 1. 專案自訂中文化標題與技術棧描述覆寫表 (Metadata Overrides)
# ---------------------------------------------------------
METADATA_OVERRIDES = {
    # 🚀 1. 個人專案 (Personal Projects)
    "Currency_chart": {
        "title": "Currency_chart",
        "category": "personal",
        "badge": "個人專案",
        "featured": True,
        "date": "2025-05",
        "topics": ["資料視覺化", "網頁應用"],
        "tech": ["Python", "Flask", "Chart.js"],
        "meta": "Python Flask, Chart.js",
        "desc": "多幣種匯率走勢圖，支援 7/30/90/180 天圖表、幣別搜尋與交換，背景資料自動更新。",
        "longDesc": "這是一個功能完整的匯率追蹤應用程式，使用 Python Flask 框架開發。系統使用 Playwright 和 Chromium 自動化瀏覽器來從 Mastercard 公開服務獲取匯率資料，並在背景自動更新。核心功能包括多時間區間圖表顯示（近 7/30/90/180 天）、幣別搜尋與快速交換介面、歷史記錄查看功能等。首次啟動時會自動檢查並更新匯率數據，如需獲取 Cookies 會自動顯示瀏覽器窗口約 10 秒，整個過程完全自動化。"
    },
    "yzuCourseBot": {
        "title": "yzuCourseBot",
        "category": "personal",
        "badge": "個人專案",
        "featured": True,
        "date": "2024-09",
        "topics": ["爬蟲自動化", "桌面應用"],
        "tech": ["Python", "Flet"],
        "meta": "Python",
        "desc": "元智大學自動選課機器人 Fork 優化版，支援 Windows、macOS、Android 與 iOS。",
        "longDesc": "這是一個針對元智大學選課系統開發的自動化工具，基於原始 yzuCourseBot 進行 fork 並針對 Windows、macOS、Android 與 iOS 環境進行優化與整合。主要改進包括：<ul><li>更新套件相容性以支援 Python 3.12。</li><li>修正各平台的依賴與打包問題。</li><li>提供完整的 Windows、macOS、Android 與 iOS 安裝與使用指南。</li><li>優化跨平台執行穩定性。</li><li>提供預編譯執行檔（exe/app/apk/ipa）降低使用門檻。</li></ul>專案提供兩種執行方式：使用 Flet 框架開發的 GUI 圖形介面版本，以及傳統的命令列版本。驗證碼識別使用 CNN 模型（.onnx）進行 OCR 識別。我使用 PyInstaller 等工具將程式打包成各平台執行檔，並建立了自動化建置流程。這個專案幫助許多同學在選課期間節省了大量時間。"
    },
    "add-subtitles-extended": {
        "title": "add-subtitles-extended",
        "category": "personal",
        "badge": "個人專案",
        "featured": True,
        "date": "2025-03",
        "topics": ["瀏覽器擴充", "多媒體工具"],
        "tech": ["JavaScript", "Web Ext", "OpenCC"],
        "meta": "JavaScript (Web Ext)",
        "desc": "Firefox/Chrome 雙平台瀏覽器字幕插件擴充版，支援線上搜尋字幕與簡繁自動轉換。",
        "longDesc": "這是一個支援 Firefox 與 Chrome 的瀏覽器擴充套件，基於原始 add-subtitles 進行修復及優化。主要功能是為網頁上的任何 video 元素新增外部字幕檔案。我新增了多項功能：<ul><li>支援 ASS/SSA 字幕格式（原本只支援 SRT、VTT）。</li><li>內建線上字幕搜尋（OpenSubtitles、Shooter/assrt、SubHD），可自動偵測標題並依語言篩選，支援設定 API Key（SubHD 無需 Key）。</li><li>支援 ZIP / 7z / RAR 壓縮檔中的字幕，提供壓縮包選檔與下載快取。</li><li>使用 OpenCC-JS 實現自動簡體中文轉繁體中文。</li><li>支援 Chrome 與 Firefox 雙瀏覽器（webpack 建置，並提供 watch 開發模式），已上架 Firefox Add-ons。</li><li>相容播放器原生全螢幕（DOM 疊層／原生文字軌雙模式自動切換，保留原站控制列），並於新版分頁面板提供外部字幕顯示開關。</li></ul>"
    },
    "Coursio": {
        "title": "Coursio",
        "category": "personal",
        "badge": "個人專案",
        "date": "2024-06",
        "topics": ["桌面應用"],
        "tech": ["Vue 3", "Electron", "SQLite"],
        "meta": "Electron",
        "desc": "基於 WannaClass 框架進行重構與優化的課表查詢與自動選課桌面應用。",
        "longDesc": "本專案參考 Wanna Class 進行架構重構與功能擴充，打造一個現代化的元智大學選課助手。技術架構由原始的 Vanilla JS + jQuery 升級為 Vue 3 + Vite + SCSS，並使用 Electron 封裝為桌面應用程式。主要功能包括：<ul><li><strong>我的課表</strong>：直觀記錄歷年課程，支援匯出功能。</li><li><strong>課程查詢</strong>：快速檢索全校課表，顯示學分、教室及教授等詳細資訊。</li><li><strong>自動選課</strong>：模擬使用者行為進行全自動化搶課，大幅提升成功率。</li><li><strong>成績查詢</strong>：快速檢閱各學期成績紀錄。</li><li><strong>系統設定</strong>：彈性調整重試頻率與登入偏好。</li></ul>專案強調安全性與效能，承諾不紀錄帳號密碼，並優化資源消耗。透過 SQLite3 管理資料並整合 Puppeteer 處理網頁自動化，有效解決了官網操作繁瑣與驗證碼搜尋的痛點。"
    },
    "n8n-launcher": {
        "title": "n8n-launcher",
        "category": "personal",
        "badge": "個人專案",
        "date": "2025-01",
        "topics": ["DevOps"],
        "tech": ["Docker", "Batchfile"],
        "meta": "Batchfile, Docker",
        "desc": "Windows 的 n8n Docker 容器圖形化管理工具，支援一鍵啟動、自動配置、備份與還原。",
        "longDesc": "這是一個專為 Windows 系統設計的 n8n Docker 容器管理工具，提供簡單易用的圖形化選單介面來管理 n8n 工作流程自動化平台。主要功能包括：<ul><li><strong>一鍵啟動</strong>：自動檢查並啟動 Docker，無需手動配置。</li><li><strong>自動配置</strong>：首次使用時自動建立 docker-compose.yml 配置檔。</li><li><strong>資料備份</strong>：一鍵備份 n8n 工作流程和 PostgreSQL 資料庫。</li><li><strong>資料還原</strong>：輕鬆還原先前備份的資料。</li><li><strong>重新安裝</strong>：快速重新安裝並可選擇保留資料。</li></ul>工具使用 Batch 腳本開發，整合 Docker Compose 來管理容器生命週期。腳本會自動檢查 Docker Desktop 運行狀態，提供友好的錯誤提示，並在服務就緒後自動開啟瀏覽器。"
    },
    "book-scraper": {
        "title": "book-scraper",
        "category": "personal",
        "badge": "個人專案",
        "date": "2025-03",
        "topics": ["爬蟲自動化", "網頁應用"],
        "tech": ["Python", "OpenCC"],
        "meta": "Python, Gradio, OpenCC, BeautifulSoup, Pandoc",
        "desc": "書籍抓取與格式化匯出工具，支援批量爬取、簡繁轉換並合成為 DOCX/PDF。",
        "longDesc": "這是一個針對書報網站的文章爬蟲工具，可批次抓取文章、進行語境式簡轉繁並輸出為格式化的 DOCX 與含書籤 PDF 檔案，同時提供免安裝網頁版與桌面 CLI。主要功能包括：<ul><li><strong>免安裝網頁版</strong>：提供 Gradio 網頁介面（Hugging Face Spaces 公開上線），三步完成貼上網址、設定範圍與轉檔下載。</li><li><strong>批次爬取與雙層目錄探測</strong>：自動辨識單冊與多冊書籍，從網址清單批次產生 Markdown 檔案。</li><li><strong>語境式簡轉繁與排版</strong>：以 OpenCC 詞庫為基準、BertCC 依上下文裁定多義字；統一思源宋體排版並產生 PDF 目錄書籤。</li><li><strong>跨平台 PDF 引擎</strong>：優先使用 LibreOffice 輸出 PDF，Windows 未安裝時自動退回 Microsoft Word COM。</li><li><strong>一鍵流程</strong>：桌面版提供 start.bat 互動介面與 main.py 批次流程。</li></ul>技術上使用 Python 開發，整合 BeautifulSoup 進行網頁解析、OpenCC 與 BertCC 進行簡轉繁、pypandoc 進行 Markdown 轉 DOCX，並以 LibreOffice／Word COM 輸出 PDF。"
    },
    "bible-tracker": {
        "title": "bible-tracker",
        "category": "personal",
        "badge": "個人專案",
        "date": "2025-02",
        "topics": ["機器人 / Bot"],
        "tech": ["TypeScript", "LINE Bot API", "GAS"],
        "meta": "LINE Bot, Google Apps Script",
        "desc": "以 LINE Bot 結合 GAS 打造的讀經進度紀錄應用，支援群組統計與完成度排名。",
        "longDesc": "這是一個以 LINE Bot + Google Apps Script (GAS) 打造的聖經與生命讀經進度追蹤應用。系統幫助小組成員記錄每日讀經、自動同步一年讀經計畫與對應的生命讀經篇目，並即時統計群組排名。主要功能包括：<ul><li><strong>多元記錄模式</strong>：支援自由讀經、一年計畫與生命讀經的獨立勾選與智慧同步。</li><li><strong>進度儀表板</strong>：即時視覺化舊約、新約及生命讀經的完成百分比。</li><li><strong>群組互動</strong>：透過 LINE Bot 取得專屬連結，並查看成員間的閱讀比例與即時排名。</li><li><strong>安全與優化</strong>：實作 SHA-256 加密的 PIN 碼驗證，並提供批次儲存邏輯以提升使用者體驗。</li></ul>專案整合了 LINE Messaging API 與 Google Sheets，展現了如何利用雲端工具解決社群協作與個人進度管理的需求。"
    },
    "Netflix-Ratings": {
        "title": "Netflix-Ratings",
        "category": "personal",
        "badge": "個人專案",
        "featured": True,
        "date": "2026-10",
        "topics": ["瀏覽器擴充", "多媒體工具"],
        "tech": ["TypeScript", "Web Ext"],
        "meta": "TypeScript (Web Ext)",
        "desc": "在 Netflix 網頁直接顯示 IMDb、爛番茄、Metacritic 等多平台評分，支援評分篩選與變暗。",
        "longDesc": "這是一個在 Netflix 網頁介面上直接顯示影視評分的瀏覽器擴充套件，整合 IMDb、爛番茄（Rotten Tomatoes）、Metacritic、Trakt、TMDb 與 Letterboxd 六大平台評分。主要功能包括：<ul><li><strong>縮圖評分徽章</strong>：將評分直接覆蓋在瀏覽頁面的電影與影集卡片上。</li><li><strong>詳細評分彈窗</strong>：在 Netflix 展開的詳情視窗中顯示多平台評分明細。</li><li><strong>評分篩選與變暗</strong>：可設定最低評分門檻，自動調暗不符合條件的片名，讓高分作品更醒目。</li><li><strong>雙 API 架構</strong>：以 MDBList 為主要資料來源、OMDb 為備援，提供本地請求用量估算與配額耗盡偵測。</li><li><strong>跨瀏覽器支援</strong>：相容 Chrome 與 Firefox（Manifest V3），已上架 Firefox Add-ons。</li></ul>可透過頁面快速控制面板、擴充套件彈窗或獨立選項頁自訂啟用平台與變暗透明度。"
    },
    # 🎓 2. 學校專案 - 期末分組報告 (Academic Final Projects)
    "1131_Chatbot_Final": {
        "title": "電影AI助手聊天機器人",
        "category": "academic",
        "badge": "學校專案 · 期末",
        "date": "2025-01",
        "topics": ["AI / LLM", "機器人 / Bot"],
        "tech": ["Python", "Flask", "Gemini"],
        "meta": "微型應用程式設計實務<br>`Line Bot`, `Gemini`, `TMDB API`",
        "meta_html": "微型應用程式設計實務 ｜ Line Bot, Gemini, TMDB API",
        "desc": "電影多模態 AI 助手，整合智能對話、電影搜尋、圖片識別和字幕翻譯等功能。",
        "longDesc": "這是一個期末分組報告專案，我們開發了一個功能豐富的多模態 AI 聊天機器人，專門提供電影相關服務。系統提供四大聊天模式：<ul><li><strong>聊天模式 (GEMINI)</strong>：與 Google Gemini AI 進行自然語言對話。</li><li><strong>電影查詢 (SEARCH_MOVIE)</strong>：搜尋 TMDB 電影資料庫獲取詳細資訊。</li><li><strong>以圖搜片 (GUESS_MOVIE)</strong>：上傳電影劇照或海報讓 AI 自動識別。</li><li><strong>字幕翻譯 (SUB_TRANSLATE)</strong>：自動生成影片字幕並翻譯成多國語言。</li></ul>技術架構使用 Flask 作為後端框架，整合 Google Gemini、LINE Bot SDK、Microsoft Azure (翻譯、語音、語言分析)、TMDB API，並使用 FFmpeg 處理多媒體檔案。系統支援 LINE Bot 和網頁版雙重介面，能夠處理圖片、音訊、影片等多媒體檔案，實現即時字幕生成與嵌入。專案採用模組化架構設計，將各功能封裝成獨立模組，便於維護與擴展。"
    },
    "1122_Web_Final": {
        "title": "卡利西里餐廳訂餐系統",
        "category": "academic",
        "badge": "學校專案 · 期末",
        "date": "2024-06",
        "topics": ["網頁應用", "AI / LLM"],
        "tech": ["Python", "Flask", "Plotly.js"],
        "meta": "網站程式設計實務<br>`Flask`, `PlotlyJS`, `Gemini`, `Canvas`",
        "meta_html": "網站程式設計實務 ｜ Flask, PlotlyJS, Gemini",
        "desc": "使用 Python Flask 開發的餐廳訂餐系統模擬應用程式，具備數據視覺化與智慧選餐。",
        "longDesc": "這是一個完整的餐廳訂餐模擬系統，使用 Python Flask 作為後端框架開發的期末分組報告專案。系統提供完整的點餐功能：<ul><li><strong>直接點餐</strong>：瀏覽完整菜單並選擇餐點。</li><li><strong>隨機點餐系統</strong>：智能推薦功能。</li><li><strong>購物車管理</strong>：即時管理訂單內容和總價計算。</li><li><strong>智能聊天機器人</strong>：整合 Google Gemini AI 與 LangChain 框架，可以回答用戶關於餐點的問題並提供個性化推薦。</li><li><strong>數據分析</strong>：使用 Pandas 處理銷售數據，並使用 PlotlyJS 繪製互動式圖表，實現多維度分析（按餐點類型、時間等維度）。</li><li><strong>營業管理模擬</strong>：包括公休時間設定、即時營業狀態更新、營業時間智能提醒。</li></ul>前端使用 HTML5 Canvas 實現創新的視覺效果，並採用響應式設計支援桌面和行動裝置。數據儲存使用 JSON 格式儲存菜單和配置數據，CSV 格式儲存銷售數據。"
    },
    "1111_WebProgramming_Final": {
        "title": "隨機選擇器與記帳系統",
        "category": "academic",
        "badge": "學校專案 · 期末",
        "date": "2023-01",
        "topics": ["網頁應用"],
        "tech": ["PHP", "MySQL", "JavaScript"],
        "meta": "Web 程式設計<br>`HTML`, `CSS`, `JS`, `PHP`, `MySQL`",
        "meta_html": "Web 程式設計 ｜ HTML, CSS, JS, PHP, MySQL",
        "desc": "結合食物與餐廳篩選的學餐隨機選擇器，並內建使用者註冊與個人記帳功能。",
        "longDesc": "這是一個校園美食隨機選擇器系統，作為 Web 程式設計課程的期末專題報告。系統提供以下功能：<ul><li><strong>隨機選擇功能</strong>：支援食物類別和餐廳類型的多層級篩選，智能推薦演算法幫助學生快速決定要吃什麼。</li><li><strong>用戶管理系統</strong>：包括用戶註冊、登入驗證、會話管理（使用 PHP Session），並實現了密碼加密與 SQL 注入防護等安全性措施。</li><li><strong>記帳系統</strong>：讓使用者可以記錄每次消費金額，支援依食物類別統計支出、依日期範圍查詢記錄、計算總消費金額等功能。</li><li><strong>歷史功能</strong>：可以查看過去的選擇記錄和消費明細，並提供視覺化消費趨勢圖表。</li></ul>技術架構使用 HTML/CSS/JavaScript 處理前端，PHP 處理後端邏輯，MySQL 資料庫儲存資料，採用正規化的資料表結構設計。系統採用響應式設計，支援手機和電腦使用。"
    },
    "1142_OpenPlatformSoftware_Final": {
        "title": "中華民國智慧財產局專利行政實務智能客服",
        "category": "academic",
        "badge": "學校專案 · 期末",
        "date": "2025-06",
        "topics": ["AI / LLM", "機器人 / Bot"],
        "tech": ["Python", "LINE Bot API"],
        "meta": "開放平台軟體<br>`RAG`, `LLM`, `Python`",
        "meta_html": "開放平台軟體 ｜ RAG, LLM, Python",
        "desc": "基於混合檢索與 LLM 技術之專利問答系統，專為中華民國智慧財產局（TIPO）專利常見問答 (FAQ) 開放資料集打造。",
        "longDesc": "這是一個專為中華民國智慧財產局（TIPO）專利常見問答 (FAQ) 開放資料集打造的專利問答系統，基於混合檢索與 LLM 技術開發。系統提供以下主要功能與特色：<ul><li><strong>混合檢索架構</strong>：整合關鍵字、BM25 與向量相似度搜尋（Hybrid Search），並搭配 CrossEncoder 進行重排序，大幅提升檢索準確率。</li><li><strong>雙代理機制 (Dual-Agent)</strong>：運用 Agent 1 進行初步回答，Agent 2 進行審查與補充，並內建對齊與覆蓋率救援機制。</li><li><strong>上下文感知與重寫</strong>：自動將使用者的提問進行上下文感知重寫，以提供更精確的檢索結果。</li><li><strong>智慧快取機制</strong>：支援精確比對與模糊比對快取，有效降低 LLM 推論成本與系統回應延遲。</li><li><strong>多端支援與本地部署</strong>：提供 Web UI 與 LINE Bot 雙平台存取，系統經過優化，可在 6GB VRAM（如 RTX 2060）的消費級設備上流暢運行。</li></ul>這個專案展示了如何結合 RAG 架構與多代理系統來解決專業領域的問答需求。"
    },
    # 📚 3. 學校專案 - 課程作業與實驗 (Academic Coursework)
    "1131_Chatbot": {
        "title": "1131 - 微型應用程式設計實務",
        "category": "academic",
        "badge": "學校專案 · 作業",
        "date": "2024-11",
        "topics": ["AI / LLM", "機器人 / Bot"],
        "tech": ["Python", "Gemini", "LangChain"],
        "meta": "微型應用程式設計實務<br>`Line Bot`, `Flask`, `Gemini`, `Azure`, `LangChain`",
        "meta_html": "微型應用程式設計實務 ｜ Line Bot, Flask, Gemini, Azure, LangChain",
        "desc": "AI 聊天機器人集合（包含網頁聊天室、Line Bot、情感分析、語音轉換、LangChain 等）。",
        "desc_html": "AI 聊天機器人集合：包含 Gemini 網頁聊天機器人、Line Bot、情感分析機器人、翻譯機器人、文字轉語音機器人等。",
        "longDesc": "這門課程的作業整合了 9 個 AI 聊天機器人和微型應用程式專案，讓我對不同 AI 服務的整合有了深入理解。專案包含：<ul><li><strong>LLM_Chatbot</strong>：使用 Google Gemini API 建立的網頁版聊天機器人，具備安全設定 and 對話功能。</li><li><strong>LLM_Line</strong>：整合 Gemini API 的 Line Bot，提供智能對話服務。</li><li><strong>LangChain</strong>：基於 LangChain 框架開發的 AI 應用程式。</li><li><strong>SentimentAnalysis</strong>：使用 Microsoft Language Service 進行情感分析，判斷文字的正向、負向或中性情緒。</li><li><strong>TextToSpeech</strong>：整合 Azure Translation 和 Speech Services 的 Line Bot，提供文字翻譯和語音合成功能。</li><li><strong>TranslatorBot</strong>：使用 Azure Translation Service 的多語言翻譯服務。</li><li><strong>TranslatorBot(+voice)</strong>：進階版翻譯機器人，支援語音輸入和語音輸出。</li><li><strong>TranslatorWeb</strong>：基於 Flask 的網頁翻譯應用程式，整合 Azure 翻譯和語音服務。</li><li><strong>GeminiSafetySetting</strong>：展示 Google Gemini API 的安全設定範例。</li></ul>技術棧使用 Python 開發，整合 Flask 框架、Google Gemini API、Microsoft Azure Cognitive Services、LangChain，以及 Line Messaging API。"
    },
    "1121_LinearAlgebra": {
        "title": "1121 - 線性代數",
        "category": "academic",
        "badge": "學校專案 · 作業",
        "date": "2024-01",
        "topics": ["演算法 / 數學", "桌面應用"],
        "tech": ["C#", "C++", "LINGO"],
        "meta": "線性代數<br>`C#`, `C++`, `LINGO`",
        "meta_html": "線性代數 ｜ C#, C++, LINGO",
        "desc": "線性代數應用（整數線性規劃 ILP、C# 幾何測量系統、點燈遊戲、RREF 計算器）。",
        "desc_html": "線性代數應用專案：整數線性規劃 (ILP)、C# 幾何測量系統、點燈遊戲、RREF 簡化階梯形矩陣計算器。",
        "longDesc": "這門課程的作業展示了線性代數在實際程式設計中的應用，包含 4 個專案：<ul><li><strong>ILP 專案</strong>：使用 C++ 生成整數線性規劃問題，並使用 LINGO 軟體解決圖形二分割問題，學習如何將實際問題轉化為數學模型。</li><li><strong>Measurement 專案</strong>：使用 C# 開發幾何測量系統，實作向量運算、矩陣轉換等線性代數概念，應用於幾何計算和測量。</li><li><strong>LightsOutGame 專案</strong>：使用 C# 實作點燈遊戲，運用線性代數來解決遊戲邏輯，理解如何用矩陣運算來處理遊戲狀態。</li><li><strong>RREF 專案</strong>：使用 C++ 實作簡化階梯形矩陣計算器，可以處理任意大小的矩陣並進行高斯消去法運算，實現線性方程組求解。</li></ul>這些專案涵蓋了矩陣運算和線性方程組求解、幾何計算和測量、整數線性規劃建模等核心概念，讓我理解到線性代數不只是抽象的數學概念，更是解決實際問題的重要工具。"
    },
    "1122_HDL": {
        "title": "1122 - 數位系統實驗（二）",
        "category": "academic",
        "badge": "學校專案 · 作業",
        "date": "2024-05",
        "topics": ["硬體 / 底層"],
        "tech": ["VHDL", "FPGA"],
        "meta": "數位系統實驗（二）<br>`VHDL`",
        "meta_html": "數位系統實驗（二） ｜ VHDL",
        "desc": "VHDL 數位電路設計（包含 ALU、狀態機、紅綠燈控制等 15 個實驗專案）。",
        "desc_html": "VHDL 數位電路設計：包含 ALU、狀態機、計數器、LED 控制、紅綠燈控制等 15 個實驗專案。",
        "longDesc": "這門課程透過 15 個實驗專案，讓我深入理解數位電路的設計與實作。專案涵蓋了從基礎到進階的各種數位電路：<ul><li><strong>Lab 04</strong>：使用 SOP/POS 方法實作布林函數，並實作八對三編碼器。</li><li><strong>Lab 05</strong>：設計基本組合邏輯電路與進階組合電路。</li><li><strong>Lab 06</strong>：實作 Moore machine 二進制編碼狀態機與序列偵測器 FSM。</li><li><strong>Lab 07</strong>：設計算數邏輯運算單元 (ALU)。</li><li><strong>Lab 08</strong>：實作移位暫存器與同步計數器。</li><li><strong>Lab 09</strong>：設計非同步清除同步載入的 60 模計數器。</li><li><strong>Lab 10-12</strong>：實作 LED 控制器、PWM 呼吸燈（自動調節 LED 亮度）、跑馬燈（LED 週期性位移電路）。</li><li><strong>Lab 13-14</strong>：設計七段顯示器計時器與 0-99 計數器。</li><li><strong>Lab 15</strong>：實作紅綠燈控制與倒數計時器。</li></ul>每個實驗都需要使用 VHDL 語言來描述電路行為，使用 Intel Quartus Prime 進行編譯，使用 ModelSim 執行 testbench 進行功能驗證，並在 FPGA 開發板上驗證功能。這個課程讓我對硬體描述語言、數位系統設計流程、狀態機設計、時序電路設計，以及硬體與軟體的差異有了深刻的理解。"
    },
    "1122_WebsiteProgrammingPractice": {
        "title": "1122 - 網站程式設計實務",
        "category": "academic",
        "badge": "學校專案 · 作業",
        "date": "2024-05",
        "topics": ["網頁應用", "AI / LLM"],
        "tech": ["Python", "Flask", "Plotly.js"],
        "meta": "網站程式設計實務<br>`Flask`, `JavaScript`, `Plotly.js`",
        "meta_html": "網站程式設計實務 ｜ Flask, JavaScript, Plotly.js",
        "desc": "網頁開發作業系列（LLM 聊天機器人、日圓匯率即時視覺化、RPG 小遊戲、亂數選擇器等）。",
        "desc_html": "網頁開發作業：LLM 聊天機器人、日圓匯率即時視覺化、RPG 小遊戲、亂數選擇器等。",
        "longDesc": "這門課程的作業涵蓋了多個 Web 開發的實務練習，包含 15 個專案，讓我對完整的前後端開發有了全面的理解：<ul><li><strong>基礎前端開發</strong>：HelloJavaScript（JavaScript 基礎測試）和 ClubCourse（JavaScript 自動排課系統）。</li><li><strong>資料視覺化專案</strong>：HelloPlotly（Plotly.js 基礎測試）、PieChart（圓餅圖製作）、LineAndScatter（折線圖與散點圖）、以及 JPYExchange（日圓匯率即時視覺化，使用 Plotly.js 繪製動態圖表並實作自動更新機制）。</li><li><strong>互動式應用</strong>：MindQuiz（JavaScript 心理測驗純前端版本）、MindQuiz_py（Python Flask 心理測驗後端版本）、RandomSelector（亂數選擇器）、以及 SimCardCalulator（SIM卡購買天數計算器）。</li><li><strong>遊戲開發</strong>：SimpleRPG（JavaScript RPG 小遊戲，練習物件導向程式設計與遊戲邏輯）和 SimpleRPG+LLM（結合 LLM 的 RPG 遊戲）。</li><li><strong>AI 應用</strong>：Chatbot（使用 Flask 整合 LLM API 開發聊天機器人，學習如何處理非同步請求與串流回應）、HelloLangChain（Google Gemini API 實作）、以及 LLMPhoto（LLM 圖片理解服務）。</li></ul>技術棧使用 HTML/CSS/JavaScript 處理前端，Python Flask 處理後端，整合 Plotly.js 進行資料視覺化，以及 Google Gemini API 和 LangChain 進行 AI 應用開發。每個專案都強調前後端的整合，讓我理解到現代 Web 開發的完整流程。"
    },
    "1122_AssemblyLanguage": {
        "title": "1122 - 組合語言與計算機組織",
        "category": "academic",
        "badge": "學校專案 · 作業",
        "date": "2024-04",
        "topics": ["硬體 / 底層", "演算法 / 數學"],
        "tech": ["RISC-V", "Assembly"],
        "meta": "組合語言與計算機組織<br>`RISC-V Assembly`",
        "meta_html": "組合語言與計算機組織 ｜ RISC-V Assembly",
        "desc": "RISC-V 組合語言實作（排列組合計算、五格姓名學分析、史坦納樹演算法）。",
        "desc_html": "RISC-V 組合語言專案：排列組合計算程式、五格姓名學分析程式、史坦納樹演算法實作。",
        "longDesc": "這門課程讓我深入理解底層計算機運作原理，透過 RISC-V 組合語言實作 3 個程式：<ul><li><strong>Combination & Permutation 專案</strong>：實作組合與排列數計算程式，包括計算 mPn（排列）、mCn（組合）、m^n（次方）、以及 mHn（重複組合），學習如何用組合語言實作階乘、排列、組合等數學運算，以及遞迴函數的組合語言實作。</li><li><strong>Nameology of the Five Elements 專案</strong>：實作五格姓名學分析程式，處理字串輸入並進行複雜的數值計算，包括輸入姓名筆劃數、計算三才五格數值等功能，練習了字串處理與迴圈控制。</li><li><strong>Steiner Trees 專案</strong>：實作史坦納樹演算法，學習如何用組合語言處理圖形演算法，包括計算圖形中的最小史坦納樹、支援座標點輸入與輸出等功能，理解了如何在低階語言中實作複雜的演算法。</li></ul>每個專案都需要仔細管理暫存器、記憶體位置，以及函數呼叫的堆疊操作，使用 RISC-V Assembly Language 編寫源碼（.asm 檔案）。開發過程中，我必須手動管理暫存器、理解指令管線化、以及處理記憶體存取。"
    },
    "1112_ComputerProgramming": {
        "title": "1112 - 程式設計二",
        "category": "academic",
        "badge": "學校專案 · 作業",
        "date": "2023-06",
        "topics": ["軟體工程", "演算法 / 數學"],
        "tech": ["C++"],
        "meta": "程式設計二<br>`C++`",
        "meta_html": "程式設計二 ｜ C++",
        "desc": "C++ 物件導向專案（Fibonacci、編碼機、Spanning Tree、撲克牌遊戲、多型計算）。",
        "desc_html": "C++ 物件導向：Fibonacci Sequence、編碼機、Graph 和 Spanning Tree、撲克牌遊戲、多型計算四邊形。",
        "longDesc": "這門課程專注於 C++ 物件導向程式設計，透過 5 個專案讓我扎實掌握 OOP 的核心概念：<ul><li><strong>BigFib 專案</strong>：實作大數運算的費波那契數列，練習遞迴與迭代的實作，以及大數運算的處理。</li><li><strong>CipherMachine 專案</strong>：實作字串處理與編碼機器，學習字元處理與檔案 I/O 操作。</li><li><strong>Graph 專案</strong>：實作圖形容器設計與路徑演算法，包括實作深度優先搜尋 (DFS) 與廣度優先搜尋 (BFS)，以及圖論與生成樹演算法。</li><li><strong>PokerDealer 專案</strong>：實作撲克牌發牌系統，練習類別設計與繼承，學習如何設計良好的物件導向架構。</li><li><strong>Quadrilaterals 專案</strong>：實作四邊形類別設計與點座標系統，深入理解虛擬函數、抽象類別與多型的概念，學習如何設計可擴展的類別層次結構。</li></ul>每個專案都強調良好的程式設計習慣，包括類別封裝、介面設計、以及程式碼重用。這些練習為我後續的軟體開發奠定了堅實的基礎。"
    },
    "1111_WebProgramming": {
        "title": "1111 - Web 程式設計",
        "category": "academic",
        "badge": "學校專案 · 作業",
        "date": "2022-11",
        "topics": ["網頁應用", "資料視覺化"],
        "tech": ["PHP", "MySQL", "JavaScript"],
        "meta": "Web 程式設計<br>`HTML`, `PHP`, `JavaScript`, `Google Charts`, `MySQL`",
        "meta_html": "Web 程式設計 ｜ HTML, PHP, JavaScript, Google Charts, MySQL",
        "desc": "網頁基礎開發作業（驗證碼系統、CSV/XML 資料處理、Google Charts 折線圖等）。",
        "desc_html": "網頁開發作業：驗證碼系統、資料處理（.csv/.xml）、Google Charts 折線圖、篩選查詢等。",
        "longDesc": "這是我第一門 Web 程式設計課程，透過多個作業讓我對基礎的 Web 開發技術有了完整的理解：<ul><li><strong>Captcha 專案</strong>：實作智能驗證碼系統，使用圖片分類驗證用戶身份，包含 IP 封鎖功能，學習如何產生圖形驗證碼並驗證使用者輸入，理解 Session 管理與安全性考量。</li><li><strong>LineChart 專案</strong>：使用 Google Charts API 製作互動式折線圖，支援 CSV 資料匯入 and 處理，學習如何將資料視覺化，以及如何處理不同格式的資料檔案。</li><li><strong>Querying 專案</strong>：實作多格式資料查詢系統，支援 CSV、XML 和 URL 資料來源的篩選 and 查詢，練習讀取與解析 CSV、XML 格式的檔案，並將資料存入資料庫，實作複雜的 SQL 查詢與前端篩選功能。</li></ul>技術棧包含 HTML 結構設計、CSS 樣式美化、JavaScript 互動處理、PHP 後端邏輯、以及 MySQL 資料庫操作。"
    },
    "1142_AI-assistedSoftwareDevelopment": {
        "title": "1142 - 人工智慧輔助軟體開發",
        "category": "academic",
        "badge": "學校專案 · 作業",
        "date": "2025-06",
        "topics": ["軟體工程", "DevOps"],
        "tech": ["C++", "Docker", "CI/CD"],
        "meta": "人工智慧輔助軟體開發<br>`C++ 20`, `Docker`, `CI/CD`",
        "meta_html": "人工智慧輔助軟體開發 ｜ C++ 20, GTest, Docker, GitHub Actions, CMake",
        "desc": "應用 AI 輔助軟體開發生命週期，包含需求、設計、測試、CI/CD 與 Docker 部署。實作 Two Sum 演算法與 CSV 查詢引擎。",
        "longDesc": "這門課程探討如何應用先進的人工智慧技術輔助軟體開發生命週期，包括需求分析、系統設計、測試計畫、自動化 CI/CD 以及容器化部署。專案包含：<ul><li><strong>Project0 - Two Sum</strong>：演算法專案。實作陣列排序與哈希表兩種方法，並進行複雜度分析與 GTest 驗證，設定 Docker 與 GitHub Actions CI。</li><li><strong>ProjectB - CSV Mini Database & Query Engine</strong>：輕量級 CSV 資料庫與查詢引擎。支援高效 CSV 解析（使用 csv-parser）、記憶體雜湊索引，並提供類 SQL 的複合條件（AND, OR）查詢引擎。</li></ul>透過這些專案實作，我深入實踐了軟體工程最佳實務，包含演算法設計與時間複雜度分析、記憶體索引與複合查詢引擎設計、vcpkg 套件管理整合、自動化測試與 CI/CD 流程、Docker 容器化打包部署，以及軟體需求、設計與測試規格書的撰寫。"
    }
}

# ---------------------------------------------------------
# 2. 本地開發與排版測試專用的 Mock 資料
# ---------------------------------------------------------
MOCK_DATA = [
    {
        "name": "Side Projects",
        "slug": "side-projects",
        "items": {
            "nodes": [
                {"name": "Currency_chart", "url": "https://github.com/tsz7250/Currency_chart", "description": None, "primaryLanguage": {"name": "Python"}},
                {"name": "yzuCourseBot", "url": "https://github.com/tsz7250/yzuCourseBot", "description": None, "primaryLanguage": {"name": "Python"}},
                {"name": "add-subtitles-extended", "url": "https://github.com/tsz7250/add-subtitles-extended", "description": None, "primaryLanguage": {"name": "JavaScript"}},
                {"name": "Coursio", "url": "https://github.com/tsz7250/Coursio", "description": None, "primaryLanguage": {"name": "JavaScript"}},
                {"name": "n8n-launcher", "url": "https://github.com/tsz7250/n8n-launcher", "description": None, "primaryLanguage": {"name": "Batchfile"}},
                {"name": "book-scraper", "url": "https://github.com/tsz7250/book-scraper", "description": None, "primaryLanguage": {"name": "Python"}},
                {"name": "bible-tracker", "url": "https://github.com/tsz7250/bible-tracker", "description": None, "primaryLanguage": {"name": "TypeScript"}},
                {"name": "Netflix-Ratings", "url": "https://github.com/tsz7250/Netflix-Ratings", "description": None, "primaryLanguage": {"name": "TypeScript"}}
            ]
        }
    },
    {
        "name": "Browser Extension",
        "slug": "browser-extension",
        "items": {
            "nodes": [
                {"name": "add-subtitles-extended", "url": "https://github.com/tsz7250/add-subtitles-extended", "description": None, "primaryLanguage": {"name": "JavaScript"}},
                {"name": "Netflix-Ratings", "url": "https://github.com/tsz7250/Netflix-Ratings", "description": None, "primaryLanguage": {"name": "TypeScript"}}
            ]
        }
    },
    {
        "name": "Academic Final Projects",
        "slug": "ug-final-projects",
        "items": {
            "nodes": [
                {"name": "1131_Chatbot_Final", "url": "https://github.com/tsz7250/undergrad-archive/tree/main/1131_Chatbot_Final", "description": None, "primaryLanguage": {"name": "Python"}},
                {"name": "1122_Web_Final", "url": "https://github.com/tsz7250/undergrad-archive/tree/main/1122_Web_Final", "description": None, "primaryLanguage": {"name": "Python"}},
                {"name": "1111_WebProgramming_Final", "url": "https://github.com/tsz7250/undergrad-archive/tree/main/1111_WebProgramming_Final", "description": None, "primaryLanguage": {"name": "PHP"}},
                {"name": "1142_OpenPlatformSoftware_Final", "url": "https://github.com/tsz7250/undergrad-archive/tree/main/1142_OpenPlatformSoftware_Final", "description": None, "primaryLanguage": {"name": "Python"}}
            ]
        }
    },
    {
        "name": "Academic Coursework",
        "slug": "ug-homeworks",
        "items": {
            "nodes": [
                {"name": "1131_Chatbot", "url": "https://github.com/tsz7250/undergrad-archive/tree/main/1131_Chatbot", "description": None, "primaryLanguage": {"name": "Python"}},
                {"name": "1121_LinearAlgebra", "url": "https://github.com/tsz7250/undergrad-archive/tree/main/1121_LinearAlgebra", "description": None, "primaryLanguage": {"name": "C#"}},
                {"name": "1122_HDL", "url": "https://github.com/tsz7250/undergrad-archive/tree/main/1122_HDL", "description": None, "primaryLanguage": {"name": "VHDL"}},
                {"name": "1122_WebsiteProgrammingPractice", "url": "https://github.com/tsz7250/undergrad-archive/tree/main/1122_WebsiteProgrammingPractice", "description": None, "primaryLanguage": {"name": "HTML"}},
                {"name": "1122_AssemblyLanguage", "url": "https://github.com/tsz7250/undergrad-archive/tree/main/1122_AssemblyLanguage", "description": None, "primaryLanguage": {"name": "Assembly"}},
                {"name": "1112_ComputerProgramming", "url": "https://github.com/tsz7250/undergrad-archive/tree/main/1112_ComputerProgramming", "description": None, "primaryLanguage": {"name": "C++"}},
                {"name": "1111_WebProgramming", "url": "https://github.com/tsz7250/undergrad-archive/tree/main/1111_WebProgramming", "description": None, "primaryLanguage": {"name": "PHP"}},
                {"name": "1142_AI-assistedSoftwareDevelopment", "url": "https://github.com/tsz7250/undergrad-archive/tree/main/1142_AI-assistedSoftwareDevelopment", "description": None, "primaryLanguage": {"name": "C++"}}
            ]
        }
    }
]

# ---------------------------------------------------------
# 3. 核心抓取邏輯 (GitHub GraphQL API)
# ---------------------------------------------------------
# 使用者 GitHub node ID（fork 專案過濾本人 commit 用）
USER_NODE_ID = "U_kgDOBc4qRg"


def fetch_github_lists(username, token):
    query = """
    {
      user(login: "%s") {
        lists(first: 100) {
          nodes {
            name
            description
            slug
            updatedAt
            items(first: 100) {
              nodes {
                ... on Repository {
                  name
                  url
                  description
                  updatedAt
                  createdAt
                  isFork
                  stargazerCount
                  primaryLanguage {
                    name
                  }
                }
              }
            }
          }
        }
      }
    }
    """ % username

    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post("https://api.github.com/graphql", json={'query': query}, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        if 'errors' in data:
            raise Exception(f"GraphQL API 錯誤: {data['errors']}")
        return data['data']['user']['lists']['nodes']
    else:
        raise Exception(f"API 請求失敗，狀態碼: {response.status_code}, 內容: {response.text}")


def fetch_fork_start_dates(username, token, fork_names):
    """對每個 fork repo 分頁查詢本人最早一次 commit 的日期（history 固定新→舊，須翻頁到底）。"""
    if not fork_names:
        return {}

    fork_dates = {}
    for name in fork_names:
        oldest = None
        cursor = None
        while True:
            after = f', after: "{cursor}"' if cursor else ""
            query = """
            {
              repository(owner: "%s", name: "%s") {
                defaultBranchRef {
                  target {
                    ... on Commit {
                      history(first: 100, author: {ids: ["%s"]}%s) {
                        totalCount
                        pageInfo { endCursor hasNextPage }
                        edges { node { committedDate } }
                      }
                    }
                  }
                }
              }
            }
            """ % (username, name, USER_NODE_ID, after)
            try:
                response = requests.post("https://api.github.com/graphql", json={'query': query}, headers={"Authorization": f"Bearer {token}"})
                if response.status_code != 200:
                    print(f"[警告] 查詢 {name} 首次修改日期失敗，狀態碼: {response.status_code}")
                    oldest = None
                    break
                data = response.json()
                if 'errors' in data:
                    print(f"[警告] 查詢 {name} 首次修改日期 GraphQL 錯誤: {data['errors']}")
                    oldest = None
                    break
                branch = data['data']['repository']['defaultBranchRef']
                if branch is None:
                    print(f"[警告] {name} 找不到 default branch，無法取得首次修改日期")
                    oldest = None
                    break
                history = branch['target']['history']
                edges = history.get('edges', [])
                if edges:
                    oldest = edges[-1]['node']['committedDate']
                if not history['pageInfo']['hasNextPage']:
                    break
                cursor = history['pageInfo']['endCursor']
            except Exception as e:
                print(f"[警告] 查詢 {name} 首次修改日期時發生錯誤: {e}")
                oldest = None
                break
        if oldest:
            fork_dates[name] = oldest
    return fork_dates


def derive_date(item, override, fork_dates=None):
    """卡片日期：override 優先；fork 取本人首次修改日；原創取 repo 建立日；皆無則 fallback。"""
    if override.get("date"):
        return override["date"]
    name = item.get("name", "")
    if item.get("isFork"):
        committed = (fork_dates or {}).get(name)
        if not committed:
            raise ValueError(
                f"無法取得 fork 專案 {name} 的首次修改日期。"
                "請在 METADATA_OVERRIDES 補上 date，或確認 GitHub API 權限與 default branch 設定。"
            )
        return committed[:7]
    created = item.get("createdAt")
    if created:
        return created[:7]
    return "2024-01"


def derive_updated(item, override, date_str):
    """排序用更新時間：repo updatedAt 優先，無則退回卡片日期。"""
    updated = item.get("updatedAt")
    if updated:
        return updated[:10]
    return date_str


def check_tag_limits(name, topics, tech, check_allowed_topics=False):
    """標籤超量與白名單提醒（只警告不截斷），維持 facet 標籤數量可控。"""
    if len(topics) > 2:
        print(f"[警告] {name} 應用類型 {len(topics)} 個（上限 2）：{topics}")
    if check_allowed_topics:
        unknown = [t for t in topics if t not in ALLOWED_TOPICS]
        if unknown:
            print(f"[警告] {name} 包含未收錄的應用類型：{unknown}（允許詞彙見 ALLOWED_TOPICS）")
    if len(tech) > 3:
        print(f"[警告] {name} 技術標籤 {len(tech)} 個（上限 3）：{tech}")


# ---------------------------------------------------------
# 5. Trip.com 橫向長卡片 HTML 產生器 (index.html)
# ---------------------------------------------------------
def generate_trip_cards_html(items, base_dir="", fork_dates=None, extension_names=None):
    html = ""
    for idx, item in enumerate(items, 1):
        name = item["name"]
        url = item["url"]
        override = METADATA_OVERRIDES.get(name, {})
        title = override.get("title", name)
        category = override.get("category", "personal")
        is_ext = bool(extension_names) and name in extension_names
        if category == "academic":
            badge = override.get("badge", "學校專案 · 作業")
        elif is_ext:
            badge = "瀏覽器插件"
        else:
            badge = override.get("badge", "個人專案")
        featured = bool(override.get("featured"))
        date_str = derive_date(item, override, fork_dates)
        updated_str = derive_updated(item, override, date_str)
        topics = override.get("topics", ["個人開發" if category == "personal" else "課程專案"])
        tech = override.get("tech", [item.get("primaryLanguage", {}).get("name") if item.get("primaryLanguage") else "GitHub"])
        desc = override.get("desc_html", override.get("desc", item.get("description") or ""))
        
        topics_str = ",".join(topics)
        tech_str = ",".join(tech)
        
        topics_html = "".join([f'<span class="trip-card__tag trip-card__tag--topic">{t}</span>' for t in topics])
        tech_html = "".join([f'<span class="trip-card__tag trip-card__tag--tech">{t}</span>' for t in tech])

        badge_cls = "academic" if category == "academic" else ("extension" if is_ext else "personal")
        featured_attr = ' data-featured="true"' if featured else ""
        ext_attr = ' data-extension="true"' if is_ext else ""

        # 偵測本地圖片是否存在
        img_local_path = os.path.join(base_dir, "assets", "img", "portfolio", f"{name}.png")
        if os.path.exists(img_local_path):
            img_src = f"./assets/img/portfolio/{name}.png"
        else:
            img_src = "./assets/img/portfolio/default.svg"

        html += f"""          <!-- Card {idx}: {name} -->
          <article class="trip-card" data-project-id="{name}" data-category="{category}"{featured_attr}{ext_attr} data-date="{date_str}" data-updated="{updated_str}" data-topics="{topics_str}" data-tech="{tech_str}" data-title="{title}">
            <div class="trip-card__media">
              <img class="trip-card__image" src="{img_src}" alt="" loading="lazy" />
              <span class="trip-card__badge trip-card__badge--{badge_cls}">{badge}</span>
            </div>
            <div class="trip-card__body">
              <div class="trip-card__header">
                <h3 class="trip-card__title">{title}</h3>
                <span class="trip-card__date">{date_str}</span>
              </div>
              <p class="trip-card__desc">{desc}</p>
              <div class="trip-card__footer">
                <div class="trip-card__tags">
                  {topics_html}{tech_html}
                </div>
                <div class="trip-card__actions">
                  <button type="button" class="trip-card__btn-detail" data-project-id="{name}">查看詳情</button>
                  <a href="{url}" class="trip-card__btn-github" target="_blank" rel="noopener noreferrer">GitHub ↗</a>
                </div>
              </div>
            </div>
          </article>\n"""
    return html

# ---------------------------------------------------------
# 6. JavaScript Projects 陣列產生器 (main.js)
# ---------------------------------------------------------
def generate_js_projects_content(all_items, base_dir="", fork_dates=None, extension_names=None):
    js = "  const projects = [\n"
    for idx, item in enumerate(all_items):
        name = item["name"]
        url = item["url"]
        override = METADATA_OVERRIDES.get(name, {})
        title = override.get("title", name)
        category = override.get("category", "personal")
        is_ext = bool(extension_names) and name in extension_names
        if category == "academic":
            badge = override.get("badge", "學校專案 · 作業")
        elif is_ext:
            badge = "瀏覽器插件"
        else:
            badge = override.get("badge", "個人專案")
        date_str = derive_date(item, override, fork_dates)
        topics = override.get("topics", ["個人開發" if category == "personal" else "課程專案"])
        tech = override.get("tech", [item.get("primaryLanguage", {}).get("name") if item.get("primaryLanguage") else "GitHub"])
        tags = override.get("tags", topics + tech)
        
        topics_js = json.dumps(topics, ensure_ascii=False)
        tech_js = json.dumps(tech, ensure_ascii=False)
        tags_js = json.dumps(tags, ensure_ascii=False)
        
        img_local_path = os.path.join(base_dir, "assets", "img", "portfolio", f"{name}.png")
        if os.path.exists(img_local_path):
            img_src = f"./assets/img/portfolio/{name}.png"
        else:
            img_src = "./assets/img/portfolio/default.svg"
            
        long_desc = override.get("longDesc")
        if not long_desc:
            desc_text = override.get("desc", item.get("description") or "此專案為開發展示，詳細內容可前往其 GitHub Repository 進行深入閱讀與暸解。")
            long_desc = f"{desc_text}<br><br>想要深入暸解更多，請點擊下方按鈕前往 GitHub 倉庫參閱程式碼與專案細節。"
            
        long_desc_js = long_desc.replace("'", "\\'").replace("\n", "\\n").replace("\r", "")
        title_js = title.replace("'", "\\'")
        
        meta = override.get("meta_html", override.get("meta", item.get("primaryLanguage", {}).get("name") if item.get("primaryLanguage") else "GitHub Project"))
        meta_js = meta.replace("'", "\\'")
        
        js += f"""    {{
      id: '{name}',
      title: '{title_js}',
      category: '{category}',
      badge: '{badge}',
      date: '{date_str}',
      topics: {topics_js},
      techStack: {tech_js},
      tags: {tags_js},
      longDesc: '{long_desc_js}',
      tech: '{meta_js}',
      image: '{img_src}',
      github: '{url}'
    }}"""
        if idx < len(all_items) - 1:
            js += ",\n"
        else:
            js += "\n"
    js += "  ];"
    return js

# ---------------------------------------------------------
# 7. 檔案區塊置換邏輯
# ---------------------------------------------------------
def update_file_between_markers(file_path, start_marker, end_marker, new_content):
    if not os.path.exists(file_path):
        print(f"[警告] 找不到檔案: {file_path}")
        return False
        
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    start_idx = content.find(start_marker)
    end_idx = content.find(end_marker)
    
    if start_idx == -1 or end_idx == -1:
        print(f"[警告] 在 {file_path} 中找不到標記 {start_marker} 或 {end_marker}")
        return False
        
    new_file_content = (
        content[:start_idx + len(start_marker)] +
        "\n" + new_content.rstrip() + "\n" +
        content[end_idx:]
    )
    
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(new_file_content)
    print(f"[成功] 已更新 {file_path} 中的動態區塊")
    return True

# ---------------------------------------------------------
# 8. 獲取最後手動提交日期 (排除機器人自動提交)
# ---------------------------------------------------------
def get_last_user_commit_date():
    try:
        date = subprocess.check_output(
            ["git", "log", "-1", "--invert-grep", "--grep=Auto-update", "--format=%as"],
            text=True
        ).strip()
        return date
    except Exception as e:
        print(f"[警告] 無法透過 Git 取得最後更新日期: {e}")
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d")

# ---------------------------------------------------------
# 9. 主程式執行
# ---------------------------------------------------------
def main():
    username = "tsz7250"
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    
    # 決定資料來源
    if token:
        print("[資訊] 偵測到 GitHub Token，開始從 API 取得動態 List 資料...")
        try:
            lists = fetch_github_lists(username, token)
        except Exception as e:
            print(f"[錯誤] 無法從 GitHub API 抓取資料: {e}")
            print("[資訊] 將自動切換至 Mock 測試模式...")
            lists = MOCK_DATA
    else:
        print("[資訊] 未偵測到 GH_TOKEN。啟用本地 MOCK 模式，載入預設專案資料。")
        lists = MOCK_DATA

    # 分類映射配置 (個人專案與學校專案)
    categories = {
        "personal": {"slug": "side-projects", "items": []},
        "extension": {"slug": "browser-extension", "items": []},
        "academic-final": {"slug": "ug-final-projects", "items": []},
        "academic-homework": {"slug": "ug-homeworks", "items": []}
    }

    # 歸檔
    for node in lists:
        slug = node.get("slug", "").lower()
        items = node.get("items", {}).get("nodes", [])
        for cat_id, cfg in categories.items():
            if slug == cfg["slug"]:
                cfg["items"] = items
                break

    # 偵測根目錄路徑
    base_dir = ""
    readme_path = "README.md"
    html_path = "index.html"
    js_path = "assets/js/main.js"

    if not os.path.exists(readme_path) and os.path.exists("../README.md"):
        base_dir = ".."
        readme_path = "../README.md"
        html_path = "../index.html"
        js_path = "../assets/js/main.js"

    # 若無 API 抓取到的清單，從 METADATA_OVERRIDES 還原 Mock
    # 「瀏覽器插件」成員 = browser-extension List 的 repo，可同時屬於個人專案
    extension_items = categories["extension"]["items"]
    extension_names = {item["name"] for item in extension_items}

    personal_items = categories["personal"]["items"] + extension_items
    academic_final_items = categories["academic-final"]["items"]
    academic_hw_items = categories["academic-homework"]["items"]

    # 依 name 去重（同一 repo 出現在多個 List 時保留第一份）
    def dedupe_by_name(items):
        seen = set()
        result = []
        for item in items:
            n = item.get("name")
            if n and n not in seen:
                seen.add(n)
                result.append(item)
        return result

    personal_items = dedupe_by_name(personal_items)

    if not personal_items:
        personal_items = [
            {"name": k, "url": f"https://github.com/tsz7250/{k}", "description": None, "primaryLanguage": None}
            for k, v in METADATA_OVERRIDES.items() if v.get("category") == "personal"
        ]

    # 確保學校專案的 URL 全面正確指向 undergrad-archive 子資料夾
    if not academic_final_items:
        academic_final_items = [
            {"name": k, "url": f"https://github.com/tsz7250/undergrad-archive/tree/main/{k}", "description": None, "primaryLanguage": None}
            for k, v in METADATA_OVERRIDES.items() if v.get("badge") == "學校專案 · 期末"
        ]
    else:
        for item in academic_final_items:
            item["url"] = f"https://github.com/tsz7250/undergrad-archive/tree/main/{item['name']}"

    if not academic_hw_items:
        academic_hw_items = [
            {"name": k, "url": f"https://github.com/tsz7250/undergrad-archive/tree/main/{k}", "description": None, "primaryLanguage": None}
            for k, v in METADATA_OVERRIDES.items() if v.get("badge") == "學校專案 · 作業"
        ]
    else:
        for item in academic_hw_items:
            item["url"] = f"https://github.com/tsz7250/undergrad-archive/tree/main/{item['name']}"

    academic_items = academic_final_items + academic_hw_items
    all_projects = dedupe_by_name(personal_items + academic_items)

    # fork 專案需取得本人首次修改日期（僅 API 模式）；Mock 模式無此資料，依賴 override/fallback
    fork_names = [item["name"] for item in all_projects if item.get("isFork")]
    if token and fork_names:
        fork_dates = fetch_fork_start_dates(username, token, fork_names)
    else:
        fork_dates = {}

    # 0. 統一檢查所有專案的標籤上限與白名單（避免 HTML/JS 重複列印警告）
    for item in all_projects:
        name = item["name"]
        override = METADATA_OVERRIDES.get(name, {})
        category = override.get("category", "personal")
        topics = override.get("topics", ["個人開發" if category == "personal" else "課程專案"])
        tech = override.get("tech", [item.get("primaryLanguage", {}).get("name") if item.get("primaryLanguage") else "GitHub"])
        check_tag_limits(name, topics, tech, check_allowed_topics="topics" in override)

    # 1. 更新 index.html 中的專案清單
    trip_cards_html = generate_trip_cards_html(all_projects, base_dir, fork_dates, extension_names)
    update_file_between_markers(html_path, "<!-- START_PROJECTS_LIST -->", "<!-- END_PROJECTS_LIST -->", trip_cards_html)

    # 3. 更新 assets/js/main.js 中的 projects 陣列
    js_projects_content = generate_js_projects_content(all_projects, base_dir, fork_dates, extension_names)
    update_file_between_markers(js_path, "// START_PROJECTS_DATA", "// END_PROJECTS_DATA", js_projects_content)

    # 4. 更新日期
    last_manual_update = get_last_user_commit_date()
    from datetime import datetime
    last_auto_update = datetime.now().strftime("%Y-%m-%d")
    
    update_file_between_markers(html_path, "<!-- START_LAST_MANUAL_UPDATE -->", "<!-- END_LAST_MANUAL_UPDATE -->", last_manual_update)
    update_file_between_markers(html_path, "<!-- START_LAST_AUTO_UPDATE -->", "<!-- END_LAST_AUTO_UPDATE -->", last_auto_update)

if __name__ == "__main__":
    main()
