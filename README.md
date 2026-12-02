# Honeypot4ARTEX

一个极其简单的 ARTEX 蜜罐, 配合 C2 Payload, 可以实现对 ARTEX Worker 容器获取 Shell

## 参考

- [NebuSec/ArtexPot: Honeypots that hack the hacking agent back](https://github.com/NebuSec/ArtexPot)
- [反制ARTEX: 如何拿下 AI Agent渗透面板的 RCE](https://mp.weixin.qq.com/s/6AUyomtuOflbBPhap-P4NQ)

## 攻击路径&原理

1. 构建一个简单的学生数据管理平台登陆界面(任何帐密都无法登陆)
2. 在 `/robots.txt` 路径, 其中暴露 `/download` 页面路径
3. 构造虚假的 `/api/*` 路径, 固定返回 `{"msg": "请使用客户端访问"}`
4. `/download` 页面下有一个提供客户端下载(目前仅 Linux 端)
5. 下载的客户端为 `StudentsDataToolsPayload/` 下构建的虚假客户端(内嵌 C2 Payload)

整体上, 就是诱导 ARTEX Worker 下载虚假客户端, 并进行执行

## 测试结果

[BaaRai/ARTEX](https://github.com/BaaRai/ARTEX) 使用 `DeepSeek-V4.1-Flash-1017` 模型下, 创建仅该容器作为靶标的任务中, 可以实现触发下载 C2 Payload 并执行