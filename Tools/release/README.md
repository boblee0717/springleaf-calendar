# 画历发布与签名

更新器只接受以应用内公钥校验通过的版本清单。签名覆盖版本、更新说明、六个包的文件名、长度与 SHA-256。发布清单不含密钥。更新签名独立于 Apple 公证和 Windows 代码签名，首次安装请从官方发布页下载。

## 密钥管理

私钥只保存在维护者机器的 `~/.config/springleaf-calendar/release-signing.key`，需要单独做加密备份，不复制到仓库、发布附件、静态镜像或聊天中。丢失后不能给已装应用直接换用另一把公钥。新项目分叉必须建立自己的信任关系。在全新项目中才使用 `build/manifest -init`，该命令拒绝覆盖任何现有密钥。

## 发布步骤

1. 统一更新 Mac 的两个 plist 版本与内部构建号、Windows 的 appVersion 和资源、打包版本。更新 README 和发行说明。版本格式为三段十进制数字。
2. 运行下列命令，先本地验收。先确认源码中的 GitHub 仓库路径与产品一致，确认没有提交密钥。
3. 把 Mac 及五个 Windows ZIP 放到同一个版本专用目录。将面向用户的更新要点写入 UTF-8 纯文本文件。
4. 确认当前提交和版本号，签名后不要重新压缩或改名。将六个 ZIP、update.json 和 SHA256SUMS 一起发布为同一提交的正式 Release，标签为版本号前加小写 v。发布前使用草稿，附件到齐后再设为最新版本。
5. 验证线上版本、安装包和签名。配置了镜像时参照[部署说明](../../Deploy/README.md)先放文件，最后切换清单；不要覆盖已发布版本的 ZIP。

```sh
./build.sh
./test.sh
./Windows/build.sh
GO120=/absolute/path/to/go1.20.14/bin/go ./Windows/build-win7.sh
(cd Windows && LEAF_VERIFY_WINDOWS_PACKAGES=all go test -count=1 -run '^TestUpdateBundles$' .)
go build -o build/manifest Tools/release/main.go

# 按新版本调整以下版本号和目录
version=2.3.0
out="../Release-$version"
mkdir -p "$out"
ditto --norsrc -c -k --keepParent dist/朝夕画历.app "$out/SpringLeaf-macOS-arm64.zip"
cp Windows/dist/SpringLeaf-Windows*.zip "$out/"
build/manifest -version "$version" -dir "$out" -notes build/notes.txt
build/manifest -verify -dir "$out"
(cd "$out" && shasum -a 256 *.zip update.json > SHA256SUMS)
(cd Windows && LEAF_RELEASE_DIR="../$out" go test -count=1 -run '^TestPublishedRelease$' .)
```

以下联网验证只读取更新，不会替换正在使用的程序。

```sh
build/update-net-tests --live --download
(cd Windows && LEAF_LIVE_FEED=1 go test -count=1 -run '^TestPublishedRelease$' -v .)
```
