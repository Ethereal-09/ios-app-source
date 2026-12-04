# iOS 软件源

在全能签或轻松签中添加[长期订阅地址](https://raw.githubusercontent.com/Ethereal-09/ios-app-source/main/app.json)。

也可以添加 [Boki 加速订阅](https://github.boki.moe/https://raw.githubusercontent.com/Ethereal-09/ios-app-source/main/app-boki.json)。加速版的订阅、IPA 和图标使用 Boki 代理。两份订阅同步更新。

## 自动更新

软件源计划在每小时第 17 分钟检查各上游仓库的最新正式 Release。也可以在 Actions 的 Update public app source 中点击 Run workflow 手动检查。GitHub 可能延迟启动定时任务。

每次检查先对比 IPA 的 SHA-256。已收录的包跳过下载，同时核对该版本的更新说明和图标。新包经过校验后发布到本仓库的 Release，图标按 Bundle ID 存在 icons 目录，订阅在同一次运行中更新。正式 Release 的正文会作为公开更新说明。

## 接入应用

公开上游在 `scripts/public-apps.json` 配置。订阅直接引用上游正式 Release 的 IPA；图标按发布标签同步到本仓库。以下步骤用于私有上游。

1. 在本仓库的 Actions Secrets 中设置 UPSTREAM_READ_TOKEN。该细粒度令牌只需对指定的上游仓库拥有 Contents 只读权限。
2. 在本仓库的 Actions Variables 中维护 UPSTREAM_APPS。它是 JSON 数组，每个应用一项，其中 repo 为上游 owner/repo，bundle 为 Bundle ID，asset 为正式 Release 的 IPA 文件名匹配规则，可选的 icon 为该标签下 PNG 图标的仓库内路径。
3. 给上游正式 Release 附上可公开分发的 IPA 并填写公开更新说明。每个应用的匹配规则应只选中一个 IPA。发布不同内容的安装包时使用新的版本号或构建号。
