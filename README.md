# 企脉｜公网网站与可执行 Demo 完整源码包

本压缩包合并了两个部分：

1. `企脉_公网网站`：可直接部署的纯静态公网网站源码；
2. `企脉_demo_可执行代码包`：基于 Python 标准库的可执行 Demo、规则逻辑、模拟输入数据和本地报告页面。

## 一、目录结构

```text
企脉_完整源码包/
├─ README.md
├─ 企脉_公网网站/
│  ├─ index.html
│  └─ README_发布说明.txt
└─ 企脉_demo_可执行代码包/
   ├─ app.py
   ├─ sample_data/case.json
   ├─ demo_output/report.json
   ├─ demo_output/report.html
   ├─ run_demo.cmd
   ├─ run_demo.ps1
   ├─ requirements.txt
   ├─ README.txt
   └─ README.md
```

## 二、运行公网网站

直接双击或用浏览器打开：

```text
企脉_公网网站/index.html
```

该网站是纯静态单页，不需要 Python、Node、数据库或外部接口。可以将整个 `企脉_公网网站` 文件夹部署到 Netlify、GitHub Pages、Cloudflare Pages 或 Vercel。

## 三、运行 Python Demo

进入目录：

```text
企脉_demo_可执行代码包
```

Windows 下可双击：

```text
run_demo.cmd
```

或在 PowerShell 中执行：

```powershell
python app.py --serve --port 8765
```

然后打开：

```text
http://127.0.0.1:8765/report.html
```

运行环境为 Python 3.10 或更高版本，仅使用标准库，不需要安装第三方依赖。

## 四、两个部分的关系

`企脉_demo_可执行代码包/app.py` 是核心源码，`企脉_公网网站` 是由它驱动的前端展示层。

运行 `app.py` 会：

1. 读取模拟材料并运行规则卡；
2. 生成 `企脉_demo_可执行代码包/demo_output/report.json` 和本地 `report.html`；
3. 使用 `企脉_公网网站/index.template.html` 生成最新的 `企脉_公网网站/index.html`；
4. 将同一份报告同步写入 `企脉_公网网站/report.json`。

公网网站通过 HTTP 访问时会优先加载 `report.json`，直接打开 `index.html` 时使用内嵌的最近一次报告作为兜底。网站不包含另一套独立的经营规则。

## 五、替换样例数据

编辑：

```text
企脉_demo_可执行代码包/sample_data/case.json
```

然后执行：

```powershell
python app.py
```

生成新的报告后，公网网站会自动同步更新；也可以在网页中点击“导入 report.json”手动加载报告。

## 六、金融辅助边界

本项目只用于资料理解、规则匹配、经营信号提示和流程辅助，不输出授信审批结论、确定性投资建议、保险赔付结论、法律合规意见或其他替代专业机构决策的内容。

资料缺失、规则冲突或需要专业判断时，应停止自动推断并转交人工确认。
