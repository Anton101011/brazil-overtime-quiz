# 巴西加班费练习 / Brazil overtime pay practice / Treino de horas extras

Trilingual (中文 / English / Português) single-page quiz for practising Brazilian overtime calculations:
hourly rate, HE 50% / 100%, interjornada, intrajornada (meal break), DSR reflex, night overtime, banco de horas.

Open `index.html` in a browser. Defaults are legal minimums (editable in Settings). For study only.

## v5 监控大屏（内部，私有仓库）

- `dashboard.html`：巴西加班监控大屏（大屏总览 / 异常复盘 / 工会地图 / 练习 / 数据接口），单文件，双击用浏览器打开。内置网点、区域、工会规则和 2026 年 1–11 月区域加班费；员工、工资、业务量在「数据接口」导入，只存在本机浏览器。
- `manual.html`：用户手册（含截图，截图为演示数据）。
- `_build/`：构建脚本。`build2.py` 从网点导出表、加班费表、工会规则表生成 data2.json；`asm.py out.html page5.html` 组装；`node t7.js out.html` 跑测试。原始 Excel 不在仓库里。

- `data/`：构建用的 3 个原始 Excel（网点导出表、2026 区域加班费表、工会打卡规则表）。含 CNPJ、电话、负责人等内部信息，仓库保持私有。
