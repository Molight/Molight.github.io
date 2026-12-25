# Molight · Modeling Light · 模拟之光

这是董怡斌的双语个人科研门户。根目录为英文，中文从 /zh/ 进入，原学术名片保留在 /academic/。未经本人逐次明确批准，不提交远端、不发布网站或向社交平台投稿。

## 本地构建和预览

在仓库根目录使用 Python 3.11 或以上版本，无第三方构建依赖。生成目录 _site 会在下一次构建时重建，勿存放手写内容。首次使用须为空或不存在。

~~~powershell
python -B -X utf8 build.py
python -B -m http.server 8787 --bind 127.0.0.1 --directory _site
~~~

访问 http://127.0.0.1:8787/ 。另开终端运行 python -B -X utf8 test_local.py 做浏览器回归，测试环境需 Playwright、Edge 和仓库旁的 outputs 目录。运行前确认本地端口属于本项目。

## 源文件

- build.py 生成双语首页、方向页、分类列表、详情、RSS、站点地图和历史跳转，校验本地资源与锚点。只将 _site 交给 Pages。禁止直接托管仓库根目录。
- portal/ 包含标志、原创晶格示意、样式、筛选与移动导航。科学示意图不表示具体物质、数据或实验。
- content/ 管理公开内容和跳转。编辑流程见 [维护手册](MAINTENANCE.md)。
- homepage/academic/ 保留原个人站三页、照片和脚本。历史 Jekyll 目录、附件和模板保留为档案，不参与构建。旧 /previous-homepage/ 保持下线。
- .github/workflows/jekyll.yml 沿用原文件名与 Pages 上传及部署方式，不运行 Jekyll。推送 master 会触发部署，请先获得授权。
