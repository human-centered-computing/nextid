[English](README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [العربية](README.ar.md) · [Kurmancî](README.ku.md) · [Español](README.es.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

# NextID

[工作流程与算法（英文）](docs/WORKFLOW.md)

英文是文档的规范版本和默认语言。翻译不改动命令和路径。

> 本页面概述英文规范 README。命令、操作说明及其他技术细节保留在英文文档中。 [详细文档及链接（英文）](README.md).

## 用途

NextID 是 NextLife 的核心身份和访问管理产品，为人员及获授权的工作负载提供统一身份基础，可在各应用中安全认证，而无需为每个应用单独注册。

## 范围与边界

支持单点登录、账户和会话管理、退出及凭据恢复。NextRole 定义角色、组和策略；NextID 应用批准的映射，各应用执行自身的访问控制。NextID-Core 提供共用基础，机构私有配置由 NextConfig 单独管理。英语和土耳其语界面主题及无障碍检查属于产品范围，不代表已全面验证。

## 状态

这是公共产品基础及独立试点，不含真实用户或机密。先前的候选版本和模拟冒烟测试已通过，但最新版本、镜像发布、逐屏验证及独立的安全和人类效益评估仍待进行。不宣称已投产。

## 相关仓库和模块

- [NextID-Core](https://github.com/human-centered-computing/nextopensource/tree/main/Core/NextID-Core)
- [NextRole](https://github.com/human-centered-computing/nextlife-framework/tree/main/NextRole)
- [NextConfig](https://github.com/human-centered-computing/nextconfig)
- [NextLife](https://github.com/human-centered-computing/nextlife-framework)
- [build and deployment notes](docs/BUILD.md)
- [NOTICE](NOTICE)
