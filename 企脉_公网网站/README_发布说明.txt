企脉｜公网 Demo 网站包

网站入口：index.html

本网站是纯静态单页：
- 不需要 Python、Node、数据库、环境变量或后端服务；
- 不引用外部 CDN、图片或接口；
- 上传到任意静态网站托管后，所有评委都可通过公网链接直接访问；
- 交互状态在浏览器内运行；
- `report.json` 存在时，页面优先加载 Demo 生成的最新报告；
- 直接双击 `index.html` 时，使用内嵌的最近一次报告作为兜底。

本网站不是独立规则系统。完整源码包中，`企脉_demo_可执行代码包/app.py` 负责生成报告，使用 `index.template.html` 更新本页面，并同步生成本目录的 `report.json`。

完整源码包中可在上级目录运行：

```powershell
python 企脉_demo_可执行代码包/app.py
```

运行完成后，将本文件夹整体部署即可发布最新报告。

推荐发布方式：Netlify Drop
1. 打开 https://app.netlify.com/drop
2. 将本文件夹整体拖入页面；
3. 等待发布完成，复制生成的 https://*.netlify.app 链接；
4. 将链接放入报名材料的“Demo 链接”或 PPT 最后一页。

其他方式：
- GitHub Pages：将 index.html 上传到仓库，Settings → Pages → Deploy from branch。
- Cloudflare Pages：创建 Pages 项目，上传本文件夹或连接 Git 仓库。
- Vercel：导入包含 index.html 的目录即可。

发布前检查：
1. 使用无痕窗口打开公网链接；
2. 点击“加载样例”；
3. 展开 SIG-02 的“查看证据链”；
4. 点击“标记已核实”，勾选一条服务任务；
5. 确认页面不出现本机路径、测试文本或未授权数据。

当前网站使用自建模拟数据，仅用于赛事演示，不构成授信审批、投资建议或保险赔付结论。

当前已发布 Demo：
https://6a7dfb022dbb02f812c27dd4--eclectic-seahorse-7ca94b.netlify.app/
