# 後續更換房屋物件操作手冊（USER_GUIDE.md）

本系統採用「程式與資料分離」的模板架構，未來製作新房屋物件時，無須修改 Three.js 核心程式碼，僅需依下列 4 步驟替換資料即可：

## 步驟 1：建立新物件資料夾
於 `docs/properties/` 下新增資料夾（例如 `docs/properties/villa-002/`），內含：
- `models/house.glb`
- `images/clean/*.jpg` 與 `images/labeled/*.jpg`
- `property.json`

## 步驟 2：確保 Blender GLB 節點命名規範
建模與匯出 GLB 時，保留以下頂層或群組節點名稱，Three.js 樓層管理器即可自動對應：
- `SITE`, `GARDEN`, `FLOOR_01`, `FLOOR_02`, `FLOOR_03`, `ROOF`, `ANNEX`, `BATH_POOL`
- 選用細部控制節點：`ANNEX_ROOF`, `F1_EXTERIOR_WALLS`, `F2_EXTERIOR_WALLS`, `F1_FURNITURE`, `F2_FURNITURE`, `F3_FURNITURE`, `ANNEX_FURNITURE`

## 步驟 3：修改 `property.json`
1. 更新 `propertyId`、`title`、`subtitle`、`summary` 與 `agency` 預留欄位。
2. 更新 `model.glbUrl` 與 `model.defaultCamera`（Three.js Y-up 座標系，對應 Blender `(X, Z, -Y)`）。
3. 調整 `floors`、`hotspots` 互動標籤座標與 `tourStops` 自動導覽路徑。
4. 更新 `images` 清單與 `features`（務必標註 `confirmed` 或 `estimated`）。

## 步驟 4：切換載入目標
於 `docs/js/main.js` 第 10 行調整 `fetch('./properties/<新物件資料夾>/property.json')`（或透過 URL 參數擴充），即可完成新物件上線。
