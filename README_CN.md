# ntn-paper-evidence · 卫星通信论文证据核查

[English](README.md) · [Skill 指令](skills/ntn-paper-evidence/SKILL.md) · [示例核查表](examples/ledger.md) · [MIT 许可证](LICENSE)

这个 Skill 从论文里的一句话出发，沿着公式、代码、图表和结果记录，检查这句话能说到什么程度。代理负责解释证据与定位缺口。配套的离线 Python 工具按人工确认的对应关系复算数值，输出每条主张的原文位置、数据范围和判断依据。

**“恢复”的是什么？** 合成案例中，重新分配资源后，四次测试都满足业务门限。但同一批测试的平均吞吐量只有 4.5 Mbit/s，参考配置为 5.0 Mbit/s。因此可以写“四次测试均达标”，不能写“恢复了参考吞吐量”。另一个例子故意把仿真延时写成硬件实测，即使数字吻合也会被标出。

## 安装与使用

~~~sh
npx skills add zcj-hitwh/ntn-paper-evidence --skill ntn-paper-evidence
~~~

可以这样问：“帮我查摘要里的主要增益。给出对应图、绘图列和原始结果行，核对样本和证据类型；证据只支持更窄结论时，给出可直接替换的一句话。”

## 复现示例

在仓库根目录运行，要求 Python 3.9 或以上，无第三方 Python 依赖。工具不联网，不改稿件，结果输出到终端。

~~~sh
python -X utf8 skills/ntn-paper-evidence/scripts/check_evidence.py examples/claims.json
python -X utf8 skills/ntn-paper-evidence/scripts/check_evidence.py examples/claims.json --format json
python -B -m unittest discover -s tests -v
~~~

示例故意保留问题，正常退出码为 **1**。六条核查中，两条声明与记录吻合，一条数值矛盾，两条范围或证据类型不匹配，一条证据不足。退出码 2 表示输入有误。[输入说明](skills/ntn-paper-evidence/references/ledger-format.md)列出了字段、舍入和加权规则；[修改示例](examples/editor_notes.md)给出了可用的改文。

配套的 [satcom-audit](https://github.com/zcj-hitwh/satcom-audit) 检查仿真设定。这个项目专门解决论文表述与证据的对应关系。它不能自动解析 PDF、证明因果，或独立鉴定人工标注的证据来源。仓库中的稿件与结果数据均为合成示例。
