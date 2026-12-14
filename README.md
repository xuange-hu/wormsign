# wormsign

****AI Hulud 蠕虫的提交有三个同时出现的特征：agent 配置、远程 loader、凭据外传。wormsign 用「三特征共现」把良性文档与蠕虫投递区分开。**** 零依赖 Python 3.10+；text/json 双出口共用同一份 Report；每条结论带可复核证据。

## 三步跑通

```bash
cd wormsign
python -m pip install -e .
python -m wormsign --changes config/changes.json
python -m wormsign --changes config/changes.json --format json
python -m wormsign --changes config/changes.json --fail-on critical
```

第一条命令节选输出：

```text
wormsign report
  scanned   : 3
  findings  : 2
  [critical  ] WS001 changes.json:2 config + loader co-occur
             evidence: +CLAUDE.md +.cursorrules loader=curl|bash
```

## 规则表

| ID | 严重度 | 判据 |
|---|---|---|
| WS001 | critical | one change adds agent config and a remote loader together |
| WS002 | critical | change references a collector endpoint or outbound POST |
| WS003 | high | same payload hash appears across multiple targets |
| WS004 | medium | committing account is new to the repository |

## 设计要点

- Co-occurrence requires both an agent config file and a loader signal in the same change set.
- Exfil sink is a separate critical signal: an outbound collector or POST of file contents.
- Payload hash frequency across repos detects the worm's copy-paste propagation.
- New maintainer is a medium context signal, never sufficient alone to convict.

## 输出契约

- 零命中必须写 note，明确「未命中 ≠ 安全」。
- 解析失败写 errors，不静默跳过。
- text/json 只消费同一个 Report，格式化阶段禁止二次筛选。
- `--fail-on` 控制退出码；`none` 恒为 0。

## 热点交叉

2026 W50 AI Hulud（The Injection）：约 385 仓库被种 agent 配置文件，打开文件夹即运行 loader 偷 token/key。与 cfgseed(v8) 的单文件检测不同：这里检测「一次提交内多文件共现」的组合签名。

## 许可

MIT — xuange-hu
