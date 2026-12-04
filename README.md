# iOS 软件源

订阅地址为 `https://raw.githubusercontent.com/OWNER/REPO/BRANCH/app.json`。首次生成后，在全能签或轻松签中添加该地址即可。将 OWNER、REPO 和 BRANCH 替换为公开仓库的账号、仓库名和默认分支。

## 配置公开仓库

将本目录作为独立仓库发布。首次推送时，Update public app source 会创建空的订阅文件。仓库变量 `SOURCE_NAME` 可设置显示名称。工作流需要推送默认分支的权限。也可以在 Actions 中手动运行以重新生成索引。

## 接入一个私有 App

1. 把 `examples/publish-ipa.yml` 复制到该 App 仓库默认分支的 `.github/workflows/publish-ipa.yml`。
2. 在该私有仓库的 Actions Variables 中设置 `PUBLIC_SOURCE_REPO`，值为公开仓库的 `OWNER/REPO`。一个 Release 有多个 IPA 时，用 `PUBLIC_IPA_NAME` 指定允许公开的完整附件名。可选变量 `PUBLIC_ICON_URL` 填公开图标地址。
3. 创建仅能访问公开软件源仓库的细粒度令牌，授予 Contents 读写权限，在私有仓库的 Actions Secrets 中保存为 `PUBLIC_SOURCE_TOKEN`。
4. 给正式 Release 附上可公开分发的 IPA，再发布。已有正式 Release 可以在 Publish IPA to public source 中手动输入原标签补发。若私有仓库通过默认 `GITHUB_TOKEN` 自动创建 Release，GitHub 会抑制后续 release 工作流触发，此时可手动补发，或将发布步骤接在现有构建流程末尾。

工作流从 IPA 的主应用 Info.plist 读取应用名、Bundle ID、版本和构建号，只上传选中的 IPA。公开 Release 正文由这些字段及可选图标地址生成。包内资源随 IPA 一起分发，请选用面向公众的构建产物。

每个应用按公开 Release 的发布时间展示最近发布的一版。公开标签包含 Bundle ID、版本和构建号，同一构建只需发布一次。撤回公开 Release 后，索引重建时会回退到该应用上一次公开的构建。
