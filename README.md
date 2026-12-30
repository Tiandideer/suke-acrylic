# SUKE Acrylic 新网站

- `docs/`：生成好的网站。GitHub Pages 发布的就是这个文件夹，**不要手动改里面的 HTML**。
- `content/products.py`：产品资料、FAQ、术语表。
- `content/resources/`：文章，一篇一个文件。
- `content/blog/`：Blog 文章，一篇一个文件。
- `content/i18n/`：西、法、日、中文翻译。每个页面都有 5 种语言。
- `build.py`：把内容生成网页。运行 `python3 build.py`。

## 平时怎么更新
在 claude.ai/code 选这个仓库，直接说，例如：
“新增一篇 Resources 文章，主题是乳白板用于灯箱时怎么选厚度。先给我看，再合并。”

## 发布
Settings → Pages → Deploy from a branch → 默认分支 → `/docs` → Save。

## 绑定域名后
把 `build.py` 里的 `SITE` 改成正式域名，再运行一次 `python3 build.py`。

字体 Archivo 使用 OFL 许可，见 `docs/assets/fonts/OFL.txt`。
