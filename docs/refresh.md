# 主页维护

[运行记录与手动刷新](https://github.com/shynloc/shynloc/actions/workflows/profile.yml) · [编辑轮换清单](https://github.com/shynloc/shynloc/edit/main/showcase.json)

GitHub Actions 每天按北京时间 00:23、06:23、12:23、18:23 排队。修改轮换清单、脚本或工作流并推送至 main 也会触发刷新。只在内容变化时提交两个 README。

- 个人简介和代表项目固定展示，作品选登每周一轮换。以 2026 年 12 月 21 日为第一周，按清单顺序循环。每个对象的 zh 和 en 分别是中英文 Markdown。图片放在 assets 目录。增加作品时在数组末尾追加一个对象，保留两种语言。清单长度变化会重新计算本周位置。
- GitHub 读取本人公开、非 Fork、未归档的仓库，每个仓库检查最近创建的 100 个 Release，排除草稿和预发布，按发布时间列出最近三个不同项目。
- 博客读取 [WordPress RSS](https://jintaoblog.com/feed)，只取最新三篇公开文章的日期、原标题和本站文章链接。英文版也保留中文原题。
- 改自我介绍、代表项目和页脚时，直接编辑两个 README 的自动标记之外的内容。自动区之间的内容由脚本维护。

数据源失败时保留该区原文，其他区照常更新。工作流会标记失败以便排查，下次定时运行自动重试。若标记损坏则停止写入。工作流仅使用 GitHub 自动提供的仓库令牌，无需保存个人密钥。

本地在已登录 gh 的环境里运行以下命令，需要 Python 3.11 或更高版本、curl 和支持 --slurp 的 GitHub CLI。

```sh
python3 -B -m unittest discover -s scripts
python3 -B scripts/refresh.py
git diff -- README.md README.en.md
```
