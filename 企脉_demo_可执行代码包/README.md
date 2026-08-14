# 企脉｜中小企业经营画像 Agent

## 可执行初赛 Demo 使用说明

本压缩包是“企脉｜中小企业经营画像 Agent”的可执行演示代码包，用于展示中小企业经营资料的结构化、规则匹配、经营信号提示和人工确认流程。

本 Demo 使用自建模拟数据，不包含真实企业或个人敏感信息。

## 一、运行环境

- Windows 10/11
- Python 3.10 或更高版本
- 仅使用 Python 标准库，不需要执行 `pip install`

可先检查 Python 是否可用：

```powershell
python --version
```

## 二、最快运行方式

### 方式 1：双击运行

双击：

```text
run_demo.cmd
```

程序会生成 Demo 报告、同步更新公网网站，并尝试打开本地网页：

```text
http://127.0.0.1:8765/index.html
```

### 方式 2：PowerShell 运行

在解压后的文件夹中打开 PowerShell，执行：

```powershell
.\run_demo.ps1
```

如果系统限制 PowerShell 脚本执行，可以直接执行：

```powershell
python app.py --serve --port 8765
```

然后在浏览器打开：

```text
http://127.0.0.1:8765/index.html
```

## 三、只生成报告

直接执行：

```powershell
python app.py
```

也可以明确指定输入和输出文件：

```powershell
python app.py --input sample_data/case.json --json demo_output/report.json --html demo_output/report.html
```

## 四、文件结构

```text
企脉_demo_可执行代码包/
├─ app.py                       # Demo 主程序：读取材料、运行规则、生成报告
├─ sample_data/
│  └─ case.json                 # 模拟企业输入数据
├─ demo_output/
│  ├─ report.json               # 结构化报告
│  └─ report.html               # 可在浏览器打开的本地报告页面
├─ run_demo.cmd                 # Windows 双击启动脚本
├─ run_demo.ps1                 # PowerShell 启动脚本
├─ requirements.txt             # 依赖说明；当前仅使用标准库
├─ README.txt                   # 原有简版说明
└─ README.md                    # 本使用说明
```

## 五、Demo 展示闭环

程序目前使用 `sample_data/case.json` 中的模拟材料，完成以下流程：

1. 读取订单截图、回款流水和合同摘要等结构化模拟材料；
2. 提取客户、订单金额、交付日期、合同账期等经营事实，并保留来源字段；
3. 运行可审计的规则卡；
4. 生成经营信号、解释、证据链和待核问题；
5. 生成客户回访、补充材料和跟踪提醒等服务任务；
6. 将结果标记为“待人工确认”。

当前示例包含三类规则信号：

- `SIG-01`：交付节点出现变动；
- `SIG-02`：相邻回款间隔拉长；
- `SIG-03`：客户集中情况需要核实。

## 六、替换输入数据

编辑：

```text
sample_data/case.json
```

然后重新运行：

```powershell
python app.py
```

建议正式演示或复赛版本进一步补充：

- 原始文件或图片的授权与脱敏说明；
- OCR、版面解析工具调用日志；
- 规则卡版本、评测集和失败案例；
- 人工修改记录；
- 模型、检索库和业务接口配置。

## 七、输出文件

### `demo_output/report.json`

机器可读的结构化报告，包含：

- 企业基本画像；
- 已识别经营事实；
- 规则命中的经营信号；
- 证据链和待核问题；
- 服务任务；
- 人工确认和审计信息。

### `demo_output/report.html`

由 `app.py` 根据报告数据生成的本地网页，可直接用浏览器打开，也可以通过内置 HTTP 服务访问。

## 八、与公网网站源码的关系

`app.py` 是核心源码。完整源码包中的公网网站位于同级目录：

```text
企脉_公网网站/
├─ index.template.html             # 公网网站模板
├─ index.html                      # 由 app.py 根据最新报告生成
└─ report.json                     # 由 app.py 同步生成，供网站加载
```

在完整源码包中运行：

```powershell
python 企脉_demo_可执行代码包/app.py
```

程序会同时完成以下工作：

1. 运行 Demo 规则逻辑；
2. 生成 `企脉_demo_可执行代码包/demo_output/report.json`；
3. 生成 `企脉_demo_可执行代码包/demo_output/report.html`；
4. 使用 `企脉_公网网站/index.template.html` 更新 `企脉_公网网站/index.html`；
5. 将同一份报告写入 `企脉_公网网站/report.json`。

网站部署或通过 HTTP 服务访问时，会优先加载 `report.json`；直接双击 `index.html` 时，则使用内嵌的最近一次报告作为兜底。因此，网站展示内容的来源始终是 Demo 的报告输出，而不是另一套独立规则。

## 九、金融辅助边界

本 Demo 只用于资料理解、规则匹配、经营风险提示和流程辅助，不输出：

- 授信审批结论；
- 确定性投资建议；
- 保险赔付结论；
- 法律或合规意见；
- 其他替代专业机构决策的结论。

当资料缺失、规则冲突或需要专业判断时，系统应停止自动推断并转交人工确认。

## 十、常见问题

### 1. 提示找不到 Python

请安装 Python 3.10 或更高版本，并确认安装时勾选了“Add Python to PATH”。

### 2. 网页没有自动打开

手动打开：

```text
http://127.0.0.1:8765/index.html
```

### 3. 8765 端口已被占用

换用其他端口，例如：

```powershell
python app.py --serve --port 8766
```

然后打开：

```text
http://127.0.0.1:8766/index.html
```
