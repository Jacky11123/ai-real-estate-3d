# 安裝與本機執行指南（INSTALL.md）

## 1. 系統需求

- **作業系統**：Windows 10 / 11（64 位元）
- **Blender**：4.2 LTS（本專案採用官方 Windows Portable 免安裝版置於 `D:\AI作業區\Tools\blender-4.2-lts\`）
- **Python**：3.10+（需安裝 `Pillow` 與 `numpy` 以產生貼圖與中文標示版配置圖）
- **Node.js / npm**：用於更新或驗證前端依賴（網頁本身為純靜態 ESM，無需打包編譯）
- **Git & GitHub CLI (`gh`)**：版本控制與 GitHub Pages 部署

## 2. 本機重建模型與圖片流程

```powershell
# 1. 產生原創程序化 PBR 貼圖
python blender/generate_textures.py

# 2. 使用 Blender Python 建立 farmhouse.blend
D:\AI作業區\Tools\blender-4.2-lts\blender.exe --background --python blender/build_farmhouse.py

# 3. 執行 Cycles GPU 渲染輸出 4K 無文字乾淨版 (A01-A08 + 空間特寫)
D:\AI作業區\Tools\blender-4.2-lts\blender.exe --background --python blender/render_images.py

# 4. 合成繁體中文標示版並輸出網頁最佳化 JPG
python blender/add_labels.py

# 5. 匯出網頁版最佳化 GLB 模型
D:\AI作業區\Tools\blender-4.2-lts\blender.exe --background --python blender/export_glb.py
```

## 3. 本機預覽 Three.js 互動網頁

```powershell
cd docs
python -m http.server 8080
```
開啟瀏覽器前往 `http://127.0.0.1:8080/` 即可體驗完整 3D 互動賞屋與靜態配置圖展示。
