# 巴西加班费练习 / Brazil overtime pay practice / Treino de horas extras

Trilingual (中文 / English / Português) single-page quiz for practising Brazilian overtime calculations:
hourly rate, HE 50% / 100%, interjornada, intrajornada (meal break), DSR reflex, night overtime, banco de horas.

Open `index.html` in a browser. Defaults are legal minimums (editable in Settings). For study only.

## v7 监控大屏（内部，私有仓库）

- `dashboard.html`：v7。首页「决策」：本月简报、需要决定的事（变化 / 原因 / 建议 / 每月 R$）、加班费预测、降本空间、补招测算、决策参数；其余页面同 v6（可拖动缩放的模块、自定义组件、接口配置与定时更新）。shadcn/ui 风格，浅色 / 深色可切换。每个模块可导出，表格可排序和筛选，图例可点击筛选。
- `manual.html`：v7 用户手册（截图为演示数据）。
- `_build/`：`page7.html` 模板，`python asm.py out.html page7.html` 组装；`node t9.js out.html` 单元测试；`python e2e.py <网点编号>` 端到端测试（Edge + Playwright，需要 out7.html 在同目录）；`man7.py` + `manual7.html` 生成手册。

## v5 监控大屏（旧说明）

- `dashboard.html`：巴西加班监控大屏（大屏总览 / 异常复盘 / 工会地图 / 练习 / 数据接口），单文件，双击用浏览器打开。内置网点、区域、工会规则和 2026 年 1–11 月区域加班费；员工、工资、业务量在「数据接口」导入，只存在本机浏览器。
- `manual.html`：用户手册（含截图，截图为演示数据）。
- `_build/`：构建脚本。`build2.py` 从网点导出表、加班费表、工会规则表生成 data2.json；`asm.py out.html page5.html` 组装；`node t7.js out.html` 跑测试。原始 Excel 不在仓库里。

- `data/`：构建用的 3 个原始 Excel（网点导出表、2026 区域加班费表、工会打卡规则表）。含 CNPJ、电话、负责人等内部信息，仓库保持私有。
