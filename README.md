# iOS 软件源

适用于全能签和轻松签。两种订阅收录相同的应用，随上游正式版同步更新。

## 添加订阅

复制下方任一地址，在签名工具的「添加软件源」中粘贴并保存。

**GitHub 直连**

```text
https://raw.githubusercontent.com/Ethereal-09/ios-app-source/main/app.json
```

**Boki 加速** · 订阅文件、IPA 和图标均通过 Boki 代理获取。

```text
https://github.boki.moe/https://raw.githubusercontent.com/Ethereal-09/ios-app-source/main/app-boki.json
```

## 收录应用

| 应用 | 用途 | 发布来源 |
| --- | --- | --- |
| <img src="icons/me.rrmm.hongguo.png" width="32" height="32" alt=""> **GuoDuo** | 红果短剧第三方客户端，支持 iPhone 和 iPad。 | [GuoDuo](https://github.com/81199000/GuoDuo/releases/latest) |
| <img src="icons/com.altman.moviepilot.png" width="32" height="32" alt=""> **MoviePilot** | 在移动端使用 MoviePilot 服务。 | [MoviePilotLite](https://github.com/singleton-altman/MoviePilotLite/releases/latest) |
| <img src="icons/com.paycalendar.local.png" width="32" height="32" alt=""> **薪日历** | 按日历记录加班，查看薪资。 | [本仓库发布页](https://github.com/Ethereal-09/ios-app-source/releases) |

软件源计划在每小时第 17 分钟检查更新，实际启动时间可能因 GitHub 调度而延迟。刷新订阅即可查看最新版本和更新说明。[查看同步记录](https://github.com/Ethereal-09/ios-app-source/actions/workflows/update-source.yml)

## 维护与接入

<details>
<summary><strong>接入公开仓库</strong></summary>

在 [公开应用配置](scripts/public-apps.json) 中添加上游仓库、Bundle ID、IPA 文件名匹配规则和图标路径。直连订阅使用上游正式 Release 的 IPA 地址，图标从同一版本标签同步到本仓库。

</details>

<details>
<summary><strong>接入私有仓库</strong></summary>

1. 在本仓库的 Actions Secrets 中配置 <code>UPSTREAM_READ_TOKEN</code>，授予该令牌对指定上游仓库的 Contents 只读权限。
2. 在 Actions Variables 的 <code>UPSTREAM_APPS</code> 数组中添加应用。<code>repo</code> 填上游仓库，<code>bundle</code> 填 Bundle ID，<code>asset</code> 填能唯一匹配 IPA 的文件名规则。可选的 <code>icon</code> 填版本标签下的 PNG 路径。
3. 发布正式 Release，附上可公开分发的 IPA，正文填写公开更新说明。安装包内容变化时，请使用新的版本号或构建号。

</details>

<details>
<summary><strong>校验与手动同步</strong></summary>

工作流先比对 IPA 的 SHA-256。已收录的包跳过下载，继续检查更新说明和图标；新包校验通过后写入索引。私有上游的安装包发布到本仓库的 Release，图标按 Bundle ID 存入 <code>icons/</code>。如需立即检查，打开上方同步记录，选择 <strong>Run workflow</strong>。

</details>
