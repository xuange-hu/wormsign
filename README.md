# wormsign


[![ci](https://github.com/xuange-hu/wormsign/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/xuange-hu/wormsign/actions/workflows/ci.yml) [![v1](https://img.shields.io/badge/tag-v1-blue)](https://github.com/xuange-hu/wormsign/releases/tag/v1)

**AI Hulud 蠕虫的提交有三个同时出现的特征：agent 配置、远程 loader、凭据外传。wormsign 用「三特征共现」把良性文档与蠕虫投递区分开。** 零依赖 Python 3.10+；text/json 双出口共用同一份 Report；每条结论带可复核证据。

## 三步跑通

```bash
cd wormsign
python -m pip install "wormsign @ git+https://github.com/xuange-hu/wormsign@v1"
python -m wormsign --changes config/changes.json
python -m wormsign --changes config/changes.json --format json
python -m wormsign --changes config/changes.json --fail-on critical
```

第一条命令输出：

```text
wormsign report
  scanned   : 3
  findings  : 7
  [critical] WS001 changes.json:1 config + loader co-occur
             evidence: r1: +agentcfg loader=curl|bash
  [critical] WS002 changes.json:1 credential exfil sink present
             evidence: r1: exfil=POST /ingest
  [critical] WS001 changes.json:3 config + loader co-occur
             evidence: r3: +agentcfg loader=npx evil
  [high    ] WS003 changes.json:1 multi-repo identical payload
             evidence: r1: hash=aa in 2 repos
  [high    ] WS003 changes.json:3 multi-repo identical payload
             evidence: r3: hash=aa in 2 repos
  [medium  ] WS004 changes.json:1 new maintainer account
             evidence: r1: new maintainer
  [medium  ] WS004 changes.json:3 new maintainer account
             evidence: r3: new maintainer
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
- `--fail-on` 控制 findings 退出码；`none` 对 findings 恒为 0；解析或 I/O 错误固定退出 2。

## 热点交叉

2026 W50 AI Hulud（The Injection）：约 385 仓库被种 agent 配置文件，打开文件夹即运行 loader 偷 token/key。与 cfgseed(v8) 的单文件检测不同：这里检测「一次提交内多文件共现」的组合签名。

## 许可

MIT — xuange-hu
