# 朝夕画历 · SpringLeaf Calendar

每天换一张桌面和屏保。一个应用里可以在「毛泽东语录」和「周杰伦」之间切换，按本地日期显示公历、星期、农历、摘句与出处。支持 macOS 和 Windows。

**[下载最新版本](https://github.com/boblee0717/springleaf-calendar/releases/latest)**　·　[Windows 使用说明](Windows/README.md)　·　[配置国内镜像](Deploy/README.md)　·　[查看独立图库](https://github.com/boblee0717/springleaf-calendar/tree/gallery-v1/art)

| 毛泽东语录 · 1 月 1 日　[原图](Previews/jan-01.jpg) | 周杰伦 · 2 月 1 日　[原图](Previews/feb-01.jpg) |
| --- | --- |
| ![娄山关](https://cdn.jsdelivr.net/gh/boblee0717/springleaf-calendar@897e815e26b3a1b85eedc920bce3954eabb83eea/Previews/jan-01.webp) | ![园游会](https://cdn.jsdelivr.net/gh/boblee0717/springleaf-calendar@897e815e26b3a1b85eedc920bce3954eabb83eea/Previews/feb-01.webp) |

## 下载

| 系统 | 版本 |
|---|---|
| Apple 芯片，macOS 14 及以上 | [Mac arm64](https://github.com/boblee0717/springleaf-calendar/releases/latest/download/SpringLeaf-macOS-arm64.zip) |
| 大多数 Intel 和 AMD 电脑，Windows 10 / 11 | [Windows x64](https://github.com/boblee0717/springleaf-calendar/releases/latest/download/SpringLeaf-Windows-x64.zip) |
| Windows on Arm | [Windows ARM64](https://github.com/boblee0717/springleaf-calendar/releases/latest/download/SpringLeaf-Windows-arm64.zip) |
| 32 位 Windows 10 | [Windows x86](https://github.com/boblee0717/springleaf-calendar/releases/latest/download/SpringLeaf-Windows-x86.zip) |
| Windows 7 SP1 64 位 | [Windows 7 x64](https://github.com/boblee0717/springleaf-calendar/releases/latest/download/SpringLeaf-Windows7-x64.zip) |
| Windows 7 SP1 32 位 | [Windows 7 x86](https://github.com/boblee0717/springleaf-calendar/releases/latest/download/SpringLeaf-Windows7-x86.zip) |

每台电脑只需下载一个压缩包。Mac 版采用本地临时签名，未做 Apple 公证。Windows 版未做商业代码签名。可在发行页下载 SHA256SUMS 核对文件，或从源码构建。

## 使用

**Mac**　解压后将「朝夕画历」放入应用程序目录并打开。在日期旁边选择主题。日期自动跟随电脑，左右箭头可临时翻页，点「今天」返回。开启「每日桌面」会立即应用当天的画历。勾选「登录时启动」后，应用可在菜单栏持续运行。关闭窗口不影响换页。

在应用内安装或更新屏保，然后按 [Apple 指引](https://support.apple.com/zh-cn/guide/mac-help/mchl4b68853d/27/mac/27) 打开墙纸设置，在「屏幕保护程序 → 自定义 → 其他」中选择「朝夕画历」。闲置启动时间应早于显示器关闭时间。系统版本不同，选项名称可能略有变化。

**Windows**　解压到固定位置，打开「朝夕画历.exe」。Windows 7 请下载[专用兼容包](Windows/WIN7.md)，打开 SpringLeaf.exe。在主窗口选主题、每日桌面及登录启动。点「安装屏保」或「更新屏保」后，程序为当前账户生成 .scr 文件，并打开系统设置供选择。升级旧版时请重新更新已安装的屏保。

切换主题会更新预览及独立屏保。已开启每日桌面时，墙纸同步更新成新主题的今天这一页。浏览其他日期不影响每日桌面。午夜自动换页。重新打开窗口、从最小化恢复、唤醒或调整系统时钟时，画历会重新读取本地日期并回到今天。暂停更新保留当前背景。能读取原静态图片时支持还原，动态墙纸、轮播等由系统设置管理。

## 版本更新

从 2.3.0 起，程序会在运行时每天检查一次版本，主窗口中也可手动点「检查更新」。Mac 菜单栏也有同名入口。可以先看版本、改动和包大小，再决定是否下载、安装并重启。只运行屏保时不会发起版本升级。2.2.0 及更早版本需要手动安装一次新版。

- 客户端内置 Ed25519 公钥，检查 [update.json](https://github.com/boblee0717/springleaf-calendar/releases/latest/download/update.json) 的签名、系统和架构，再核对 ZIP 的长度与 SHA-256。安装前还会检查包内的程序身份和版本，防止 Windows 7 收到 Windows 10 的包。
- 安装位置不可写或替换失败时，按窗口提示使用已验证的包手动安装。更新会保留设置，应用安装的匹配版本屏保也会同步升级。若屏保来自其他版本，请在主窗口再点一次「更新屏保」。
- 应用内的「关注公众号」仅在点击后显示「BobLee 的流水账」的微信二维码。图片在本地加载，壁纸和屏保均不显示推广内容。

## 按需加载与离线使用

- **预装**　包括 2026 年 12 月 31 日的起始页与 2027 年 1 月两个主题的全部配图。去重后共 48 张 JPEG，全年文字和日期算法均在本地。
- **缺图**　自动换日、预览或屏保需要某幅插画时，先查预装资源和本地缓存。未命中才从 GitHub 下载这张图，无需登录。不会在首次启动时下载整个图库。
- **断网**　先使用本地相近明暗的底图，保留所选日期的文字与出处。网络恢复后自动重试，校验通过再替换。离线替代图可能重复。macOS 的系统屏保宿主若限制联网或使用独立缓存，其缓存命中与桌面应用可能不同。
- **图片异常**　如果连备用图也无法读取，桌面和屏保会用适合文字明暗的纯色底纸，照常显示日期、正文和出处。图库清单损坏时停用图片加载，请重新安装以恢复插画。
- **校验**　[图库清单](Resources/gallery.json) 固定 Git 提交、每张图的文件长度和 SHA-256。只接受匹配的 2560 × 1440 JPEG。新图先验证再写入缓存。客户端不会从图库加载可执行代码。
- **网络**　默认向 raw.githubusercontent.com 请求相应的 JPEG，从 GitHub Releases 读取更新清单和已确认的安装包。下载服务会看到 IP 和相应请求路径。可在本地[配置镜像](Deploy/README.md)，失败时回退到 GitHub。点击出处或歌曲信息时由浏览器打开第三方网页。没有内置分析服务或账号系统。
- **缓存**　Mac 使用用户缓存中的 `local.springleaf.calendar/Art-v1`，最多保留 62 张下载图；Windows 使用 `%LOCALAPPDATA%\SpringLeaf\art`。清理图片缓存后会在需要时重新获取。

## 2027 年内容

「毛泽东语录」有 365 条不同摘句，按原文意境配 29 幅插画。可查阅[按日期整理的出处](Resources/Sources.md)。「周杰伦」选用 187 首演唱或合唱歌曲的短摘句。2027 年的 365 个摘句和配图均不重复。每页标明歌名及演唱者，静音显示，不包含音频。

文字资料包括原文、转载及文字检索摘文，部分回忆和口述记录存在不同版本。部分外链可能失效或受地区限制。歌曲及文字权利归各自权利人。插画为创作场景，使用原创矢量绘图程序和图像生成工具制作。日历按 366 天一轮重复使用内容，公历、星期按真实日期计算。Windows 农历表覆盖 2020 至 2099 年。

## 从源码构建

主分支包含桌面程序、屏保、文字层、清单、首月插画和测试。独立的 `gallery-v1` 分支只放底图。可用浅克隆避免下载整个图库。

```sh
git clone --depth 1 --single-branch https://github.com/boblee0717/springleaf-calendar.git
cd springleaf-calendar
```

Mac 需要 Apple Command Line Tools 和 Bash。以下命令只构建和离线测试，不安装程序，不会替换实际墙纸。

```sh
./build.sh
./test.sh
```

常规 Windows 版使用 Go 1.23 或更新版本及 Bash，在 macOS 上也能交叉编译。构建会生成 x64、ARM64、x86 三套压缩包，并检查架构和打包内容。

```sh
./Windows/build.sh
```

可选联网测试会取一张未预装的图片。Mac 用 `./check-live.sh` 测试从 1 月末换到 2 月初、预览替换、模拟桌面更新和缓存回读。Go 加载器的联网验证方式见 [Windows 说明](Windows/README.md)。测试使用隔离目录。

发布时，通过 [索引脚本](Tools/index_gallery.py) 将已提交的图库版本和首月素材固定到两个客户端。Mac 端可用 `./Tools/typeset.sh` 重新生成 Windows 文字图集。普通构建直接使用已提交的图集。


Windows 7 兼容版另用 [Go 1.20.14](https://go.dev/dl/#go1.20.14) 构建，并且与常规产物隔离。[Go 官方版本说明](https://go.dev/doc/go1.20)和[微软生命周期说明](https://learn.microsoft.com/en-us/lifecycle/products/windows-7)列出了旧系统的支持边界。仅在确需兼容时使用。

```sh
GO120=/absolute/path/to/go1.20.14/bin/go ./Windows/build-win7.sh
```

维护者可查阅[版本发布与签名](Tools/release/README.md)。已做本地渲染、签名校验、失败回滚、安装包及架构检查。Windows 系统的真实安装、桌面、屏保与更新重启仍需在对应版本实机确认。
