# depconfuse


[![ci](https://github.com/xuange-hu/depconfuse/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/xuange-hu/depconfuse/actions/workflows/ci.yml) [![v1](https://img.shields.io/badge/tag-v1-blue)](https://github.com/xuange-hu/depconfuse/releases/tag/v1)

**`acme-cor3` 和 `acme-core` 只差一个字符,包管理器却会当成两个包。depconfuse 用手写编辑距离找出抢注、拼写错误和同形字依赖。** 零依赖 Python 3.10+；text/json 双出口共用同一份 Report；每条结论带可复核证据。

## 三步跑通

```bash
cd depconfuse
python -m pip install "depconfuse @ git+https://github.com/xuange-hu/depconfuse@v1"
python -m depconfuse --deps config/requirements.txt
python -m depconfuse --deps config/requirements.txt --format json
python -m depconfuse --deps config/requirements.txt --fail-on critical
```

第一条命令输出：

```text
depconfuse report
  scanned   : 5
  findings  : 5
  [critical] DC001 requirements.txt:3 edit-distance-one from protected namespace
             evidence: name=acme-cor3 protected=acme-core distance=1
  [high    ] DC002 requirements.txt:2 common typosquat candidate
             evidence: name=reqeusts likely=requests
  [high    ] DC004 requirements.txt:4 homoglyph substitution
             evidence: name=auth1ib homoglyph l->1
  [medium  ] DC003 requirements.txt:4 internal-looking package without scope
             evidence: name=auth1ib scope=none
  [medium  ] DC003 requirements.txt:5 internal-looking package without scope
             evidence: name=internal-auth scope=none
```

## 规则表

| ID | 严重度 | 判据 |
|---|---|---|
| DC001 | critical | package name is one edit away from a protected internal package |
| DC002 | high | package matches a known misspelling of a popular package |
| DC003 | medium | name looks internal but has no scope or namespace prefix |
| DC004 | high | digits replace visually similar letters in a package name |

## 设计要点

- Levenshtein distance is hand-written so there is no dependency and the metric is reproducible from the source.
- Protected names and common typos are explicit constants, so a false positive can be traced to a specific list entry.
- Homoglyph detection is directional: a digit must appear where a visually similar letter is absent.

## 输出契约

- 零命中必须写 note，明确「未命中 ≠ 安全」。
- 解析失败写 errors，不静默跳过。
- text/json 只消费同一个 Report，格式化阶段禁止二次筛选。
- `--fail-on` 控制 findings 退出码；`none` 对 findings 恒为 0；解析或 I/O 错误固定退出 2。

## 热点交叉

2026 热点：依赖混淆是供应链高频入口,pinsentry 管钉版、sbom-poison-diff 管 SBOM 投毒,depconfuse 补「名字层面」的抢注与同形字检测。

## 许可

MIT — xuange-hu
