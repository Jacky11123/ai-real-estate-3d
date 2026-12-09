# AI 房仲 3D 互動賞屋展示系統 V1.0（可重複使用模板）

整合 **Blender + Python (`bpy`) + glTF/GLB + Three.js** 的商業級房地產 3D 空間視覺化與互動賞屋模板。

## 專案特色

- **雙成品同步架構**：Blender 建立單一 3D 建築來源，同步產出 4K 擬真建築配置圖（`A01`–`A08`）與網頁即時互動 `GLB` 模型，確保靜態圖與 3D 網頁結構完全一致。
- **可重複使用模板**：所有物件名稱、介紹、樓層節點、空間標籤、導覽路線與圖片路徑皆抽離至 `docs/properties/<property-id>/property.json`。
- **完整互動功能**：360° 旋轉縮放、樓層平滑切換、7 種展示模式（含樓層分解動畫）、空間互動標籤、10 站自動導覽、白天／黃昏／夜晚情境、靜態配置圖全螢幕縮放與下載、QR Code 與 LINE 分享，以及 WebGL 不支援時自動降級備援。
- **響應式設計**：支援桌面大螢幕側邊控制面板與手機觸控全螢幕操作。

## 專案結構

- `blender/`：`model_config.json`、`generate_textures.py`、`build_farmhouse.py`、`render_images.py`、`add_labels.py`、`export_glb.py`（大型 `.blend` 原始檔依 `.gitignore` 保留於本機）。
- `docs/`：GitHub Pages 靜態網站根目錄（含 `.nojekyll`、`index.html`、模組化 JS/CSS、固定版本 Three.js `vendor/three/` 與展示物件 `properties/farmhouse-001/`）。
- `documentation/`：安裝、部署、測試、建模推估說明、素材授權與後續換屋操作手冊。

## 免責聲明

本系統為 AI 輔助 3D 空間模擬展示模板，非實際丈量、建築施工圖或正式不動產廣告。建物格局、尺寸、建材、設備及使用現況，以現場勘查及正式文件為準。
