# 维护手册

## 首页构图

在新标签页直接打开英文或中文首页时，先展示原子形标志、大写字标 MOLIGHT 和进入提示。三者是同一个按钮，点击任一区域或按回车键、空格键进入，当前标签页在刷新和切换语言后保留进入状态。站内返回、带锚点的书签和内页直达链接跳过开场。标志沿用 portal/mark.svg，字标和轨道在 build.py 的 entrance 函数中绘制，开场交互由 portal/entrance.js 控制，底部网格由 portal/lattice.py 生成。关闭脚本仍可直接浏览首页。

中英文门户首页、栏目和详情页共用顶栏和页脚。左上角只显示原子形标志，点击返回当前语言首页。导航位置、底色、当前栏目高亮和页脚布局均使用同一套规则。学术名片保留独立版式。

首页封面从上到下为 MOLIGHT、MODELING LIGHT 和当前语言的标语。第二行用橙色突出 MO 与 LIGHT，中文首页在同一行保留“模拟之光”。

首页五个入口等宽，标题按词组分两行，断行位置由 build.py 的 home_breaks 指定。标题和详情来自 content/topics.json，首页短句独立维护在 content/summaries.json，键为相同方向标识，数组顺序为英文、中文。首页与科学研究列表页共用 build.py 的 topic 函数，按方向标识引用 portal/symbols.svg 中同一图标，列表页不再显示序号。方向详情与学术名片独立维护。首页封面不重复放置研究和学术名片按钮，保留顶部导航和方向区锚点 #directions，老书签 #research 仍指向名片。

五个入口按 content/topics.json 的顺序显示。原子尺度物理机制（atoms）、计算方法与多尺度模拟（methods）、机器学习势函数（potentials）、实验驱动的材料建模（experiments）、人工智能辅助科研（ai）。多尺度模拟归入计算方法，原有中英文 research/scales/ 链接会跳转到相应语言的 research/methods/。添加成果时，势函数的训练和验证归入第三项，人工智能辅助材料筛选和实验规划归入第五项。

封面使用 portal/surface.webp，是弯曲晶格的概念示意，蓝色和橙色不表示实际元素。日常构建直接使用现成图片，无需安装图形库。仅需重新绘制时，才在仓库根目录使用含 NumPy 和 Pillow 的环境运行 portal/surface.py。生成后检查两种语言的文字对比度与窄屏裁剪。

## 双语研究详情与代表作

研究总览介绍由 content/topics.json 维护。五个研究方向的独立页面使用 content/features.json，按方向标识索引，每对文案按英文、中文排列。研究页自动关联入选该方向的代表作。个人名片沿用英文，深蓝返回栏和三个研究标题根据同站来源及当前标签页的 molight.locale 返回相应语言的门户。

原创示意图由 portal/illustrations.py 在构建时生成，不代表实测原子构型或计算结果。两篇代表作沿用原版的文字列表、作者署名与 DOI 详情页，相关成果也使用同一排版。Acta 条目沿用原站简写题名，完整题名可见[期刊记录](https://doi.org/10.1016/j.actamat.2025.120880)。

在仓库根目录执行 `python -B -X utf8 build.py` 构建。预览可用 `python -B -m http.server 8787 --bind 127.0.0.1 --directory _site`，请勿在 Windows 中把预览进程的工作目录设为构建时需要替换的 _site。访问本机预览后，使用项目测试环境运行 `python -B -X utf8 test_local.py`。

## 门户与个人论文列表

门户首页只放五个研究方向，封面不展示作者署名。门户的论文栏目、关联成果、订阅和站点地图只使用明确标记为 portal=true 的论文，当前为 Nature Communications 和 Acta Materialia 两篇。少于三篇时直接列出并链接至个人完整论文列表。新论文模板默认不入选，入选标记不等于公开授权。完整个人论文页在 homepage/academic/publications/index.html 独立维护，保留全部论文与检索功能。研究方向页只在有关联成果时显示成果列表，否则仅保留论文栏目入口。若调整精选范围，请核对方向归类并复测。

## 添加成果

1. 在仓库外私有目录复制 templates/ 下对应 JSON。三类记录分别对应论文、软件和科研日志。科研日志沿用 insights 标识和原有中英文网址，模板为 templates/insights.json。社交文案只作人工编辑草稿，禁止自动发帖。不要把未获许可的内容、联系记录、凭据或涉密数据放入 Git，包括草稿分支。
2. id 用永久英文小写短横线标识。date 用 YYYY-MM-DD 或仅已知的 YYYY。科研日志建议填完整日期，按日期从新到旧排列，同日按录入顺序展示。日志不设分类和筛选，列表只列日期与标题。论文和软件的 category 从 content/categories.json 选，topics 从 content/topics.json 选一个或多个标识。source 写可公开核验的出处，作者和题目按发表原文填写。title、summary、body、alt 支持字符串或 en、zh 对象，缺失语言自动回退。正文纯文本，空行分段。keywords、history、references 用字符串数组，related 用已有记录 id 数组。
3. 论文状态从 Preprint、Under Review、Accepted、Published 选。仅预印本用 Preprints 分类，审稿中不得标 Published，正式见刊后更新分类、状态、DOI 和 history，保留 arXiv 版本链接。Working Papers 必须有公开许可。软件状态从 Concept、In Development、Experimental、Validated、Released 选，验证须有证据和适用范围。开发状态和工程验收分开。外链仅 HTTPS，PDF、image、animation 可指向 /media/ 下的独立公开文件，动画用 MP4 或 WebM，图像可用 GIF。仅复制被引用的文件。PDF 在 links.PDF 填写；正文用于在线阅读。
4. 本人确认作者授权、合作协议、数据与图像许可、专利和核材料公开边界后，才将 approved 设为 true 并加入 content/records.json。此标记仅供校验，不代表远程发布许可。首次导入的 true 仅表示沿用公开旧站。中英文门户首页只展示五大科研方向。社交链接在 content/social.json 配置，空值隐藏。
5. 重建、检查日志、本地预览、对照来源核验，再由本人批准发布。门户的论文、软件和科研日志由 JSON 驱动。学术档案单独维护，新增个人论文要同步 homepage/academic/publications/index.html、计数和年份按钮，必要时更新学术首页精选。会议记录修改 homepage/academic/talks/index.html 并同步学术首页三条精选。旧链接映射在 content/redirects.json，目标 id 必须保留。新旧站资源勿混用。

## 自动化边界

智能体只生成本地候选 JSON、证据清单、差异和双语社交草稿。成果审核后由本人另行批准 arXiv 提交，取得真实标识再写入网页。分别审阅 X 英文稿与小红书中文稿。校验程序不能核查科学真伪、署名许可或保密等级。每次远程写入、公开站点、平台投稿都必须单独明确批准，当前仓库不提供自动投稿接口。

## 发布及撤回

仅在获批之后核对 origin/master 是否仍为基线，若有新提交先合并复测。检查 git diff local-before-molight..HEAD，核对生成目录和公开文件清单。对当前单提交版本可在本地 master 快进合并 molight-local，再经批准推送 master。Actions 上传 _site；核验根页、中文、学术档案、订阅、7 个旧跳转及旧站 404。若仓库要求拉取请求则走审阅流程。

未发布时可直接 git switch master 回看原网站源文件。完整独立恢复可用 git clone -b master ../outputs/pre-molight.bundle ../Molight-restored 。发布后在最新 master 上 git revert 对应门户提交，核对撤回差异后经批准推送，复查 Pages。不要强推、删除历史或启用旧 Jekyll。
