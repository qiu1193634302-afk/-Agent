企脉｜中小企业经营画像 Agent 可执行 Demo

一、运行环境
- Python 3.10 或更高版本。
- 只使用 Python 标准库，不需要 pip install。
- 初赛样例为自建模拟数据，不包含真实企业或个人敏感信息。

二、Windows 一键运行
双击 run_demo.cmd。程序会生成 demo_output/report.json 和 demo_output/report.html，并打开本地网页：
http://127.0.0.1:8765/report.html

三、命令行运行
在本目录打开 PowerShell：
python app.py

只生成报告：
python app.py --input sample_data/case.json --json demo_output/report.json --html demo_output/report.html

启动本地网页：
python app.py --serve --port 8765

四、Demo 展示闭环
1. 读取订单截图、回款流水、合同摘要对应的结构化模拟材料；
2. 生成带来源字段的经营事实；
3. 运行交付节点、回款间隔、客户集中三张规则卡；
4. 输出经营信号、解释、证据链、待核问题与服务任务；
5. 对全部结果标记“待人工确认”，并显示金融辅助边界。

五、输入数据
编辑 sample_data/case.json 即可替换企业样例。正式复赛版本建议增加：
- 原始文件/图片的授权与脱敏说明；
- OCR/版面解析工具调用日志；
- 规则卡版本、评测集、失败案例和人工修改记录；
- 可替换模型、检索库与业务接口的配置文件。

六、边界说明
本 Demo 只做资料理解、规则匹配、风险提示和流程辅助，不输出授信审批结论、确定性投资建议、保险赔付结论、法律合规意见或其他替代专业机构决策的内容。资料缺失、规则冲突或需要专业判断时，系统应停下来并转人工。
