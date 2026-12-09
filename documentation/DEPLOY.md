# GitHub Pages 部署指南（DEPLOY.md）

## 1. 部署前安全檢查清單

1. 確認 `.gitignore` 已排除 `*.blend`、`*.pdf`、`*.mp4`、`blender/renders/`。
2. 確認 `docs/` 內不含任何屋主姓名、地址、地號、電謄字號、帶有浮水印的原照片或 GitHub Token。
3. 確認 `docs/.nojekyll` 存在，且所有資源皆使用相對於 `docs/` 的路徑（`./...`），相容於 `https://<USERNAME>.github.io/ai-real-estate-3d/` 子目錄。

## 2. 使用 GitHub CLI (`gh`) 部署

```powershell
# 1. 登入 GitHub 帳號
gh auth login -h github.com

# 2. 初始化 Git 並提交
cd ai-real-estate-3d
git init -b main
git add .
git commit -m "feat: initial AI real estate 3D interactive showcase template"

# 3. 建立公開 Repository 並推送
gh repo create ai-real-estate-3d --public --source=. --remote=origin --push

# 4. 啟用 GitHub Pages (main 分支 /docs 資料夾)
gh api -X POST repos/<GITHUB_USERNAME>/ai-real-estate-3d/pages -f "source[branch]=main" -f "source[path]=/docs"
```

## 3. 正式網址與未來商業遷移

- GitHub Pages 預期網址：`https://<GITHUB_USERNAME>.github.io/ai-real-estate-3d/`
- 未來正式商業用途時，可直接將 `docs/` 靜態資料夾部署至 **Cloudflare Pages**、Netlify 或自架 HTTPS 主機，無須修改任何程式碼。
