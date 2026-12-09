# 功能測試與驗證報告（TEST.md）

## 1. Blender 模型與匯出驗證

| 測試項目 | 執行方式 | 結果 |
| :--- | :--- | :--- |
| Blender 4.2.23 LTS 建模執行 | `blender --background --python blender/build_farmhouse.py` | ✅ 成功產出 `farmhouse.blend`，10 張程序化 PBR 貼圖全數打包 |
| Cycles GPU (OPTIX) 4K 渲染 | `blender --background --python blender/render_images.py` | ✅ 成功產出 `A01`–`A08` 4K 無文字乾淨版 + 4 張空間特寫圖 |
| 繁體中文標示版合成 | `python blender/add_labels.py` | ✅ 合成 `A01`–`A08` 中文標示版（PNG + JPG）與網頁最佳化 JPG |
| GLB 模型匯出與節點檢查 | `blender --background --python blender/export_glb.py` + Node.js 解析 | ✅ 產出 `1.43 MB` GLB（遠低於 25 MiB 上限），440 節點中 `SITE`, `GARDEN`, `FLOOR_01`, `FLOOR_02`, `FLOOR_03`, `ROOF`, `ANNEX`, `BATH_POOL` 等控制節點全數齊備 |

## 2. Three.js 互動網頁瀏覽器實測（本機 HTTP 伺服器）

| 測試項目 | 測試結果 | 備註 |
| :--- | :---: | :--- |
| 首頁雙入口與免責聲明 | ✅ 通過 | 正確顯示標題、副標題、雙入口按鈕與免責聲明 |
| 初次進入 3D 互動賞屋 | ✅ 通過 | 自動偵測視窗尺寸並立即渲染 WebGL 畫布與空間標籤 |
| 360° 旋轉、縮放、平移、重設與自動旋轉 | ✅ 通過 | OrbitControls 平滑阻尼正常 |
| 樓層切換（全棟／1F／2F／3F／庭院／增建） | ✅ 通過 | 攝影機平滑飛行並自動隱藏遮擋結構 |
| 展示模式（完整／剖面／去屋頂／去外牆／分解／俯視） | ✅ 通過 | 含樓層垂直分解平滑動畫與家具／標籤開關 |
| 空間互動標籤與資訊卡 | ✅ 通過 | 點擊標籤平滑飛往該空間並開啟圖文卡片（標示實景確認／推估） |
| 10 站自動賞屋導覽 | ✅ 通過 | 支援開始、暫停、繼續、結束與進度提示 |
| 日夜切換（白天／黃昏／夜晚） | ✅ 通過 | 同步調整天空、環境光、太陽與室內庭園點光源 |
| 靜態擬真配置圖瀏覽器 | ✅ 通過 | 支援 `A01`–`A08` 切換、乾淨版／標示版切換、縮放與下載 |
| 分享與 QR Code | ✅ 通過 | 本機純 JS 生成 QR Code Canvas，支援複製網址與 LINE 分享 |
| 手機版響應式介面（390×844） | ✅ 通過 | 頂部按鈕單行橫排、可展開收合控制面板，無破版或 Console 錯誤 |
| 網路資源載入（50 筆請求） | ✅ 通過 | 全部 HTTP 200，無 404 或未捕捉 JS 錯誤 |
