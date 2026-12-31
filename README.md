# 朝夕画历 · SpringLeaf Calendar

每天换一张桌面和屏保。一个应用里可以在「毛泽东语录」和「周杰伦」之间切换，按本地日期显示公历、星期、农历、摘句与出处。支持 macOS 和 Windows。

**[下载最新版本](https://github.com/boblee0717/springleaf-calendar/releases/latest)**　·　[Windows 使用说明](Windows/README.md)　·　[查看独立图库](https://github.com/boblee0717/springleaf-calendar/tree/gallery-v1/art)

| 毛泽东语录 · 1 月 1 日 | 周杰伦 · 2 月 1 日 |
| --- | --- |
| ![娄山关](Previews/jan-01.jpg) | ![园游会](Previews/feb-01.jpg) |

## 下载

| 系统 | 版本 |
|---|---|
| Apple 芯片，macOS 14 及以上 | [Mac arm64](https://github.com/boblee0717/springleaf-calendar/releases/latest/download/SpringLeaf-macOS-arm64.zip) |
| 大多数 Intel 和 AMD 电脑，Windows 10 / 11 | [Windows x64](https://github.com/boblee0717/springleaf-calendar/releases/latest/download/SpringLeaf-Windows-x64.zip) |
| Windows on Arm | [Windows ARM64](https://github.com/boblee0717/springleaf-calendar/releases/latest/download/SpringLeaf-Windows-arm64.zip) |
| 32 位 Windows 10 | [Windows x86](https://github.com/boblee0717/springleaf-calendar/releases/latest/download/SpringLeaf-Windows-x86.zip) |

每台电脑只需下载一个压缩包。Mac 版采用本地临时签名，未做 Apple 公证。Windows 版未做商业代码签名。可在发行页下载 SHA256SUMS 核对文件，或从源码构建。

## 使用

**Mac**　解压后将「朝夕画历」放入应用程序目录并打开。在日期旁边选择主题，点日期可以跳到指定日。开启「每日桌面」会立即应用当天的画历。勾选「登录时启动」后，应用可在菜单栏持续运行。关闭窗口不影响换页。

在应用内安装或更新屏保，然后按 [Apple 指引](https://support.apple.com/zh-cn/guide/mac-help/mchl4b68853d/27/mac/27) 打开墙纸设置，在「屏幕保护程序 → 自定义 → 其他」中选择「朝夕画历」。闲置启动时间应早于显示器关闭时间。系统版本不同，选项名称可能略有变化。

**Windows**　解压到固定位置，打开「朝夕画历.exe」。在主窗口选主题、每日桌面及登录启动。点「安装屏保」或「更新屏保」后，程序为当前账户生成 .scr 文件，并打开系统设置供选择。升级旧版时请重新更新已安装的屏保。

切换主题会更新预览及独立屏保。已开启每日桌面时，墙纸同步更新成新主题的今天这一页。浏览其他日期不影响每日桌面。午夜自动换页，睡眠期间跨日则在唤醒后检查。暂停更新保留当前背景。能读取原静态图片时支持还原，动态墙纸、轮播等由系统设置管理。

## 按需加载与离线使用

- **预装**　包括 2026 年 12 月 31 日的起始页与 2027 年 1 月两个主题的全部配图。去重后共 48 张 JPEG，全年文字和日期算法均在本地。
- **缺图**　自动换日、预览或屏保需要某幅插画时，先查预装资源和本地缓存。未命中才从 GitHub 下载这张图，无需登录。不会在首次启动时下载整个图库。
- **断网**　先使用本地相近明暗的底图，保留所选日期的文字与出处。网络恢复后自动重试，校验通过再替换。离线替代图可能重复。macOS 的系统屏保宿主若限制联网或使用独立缓存，其缓存命中与桌面应用可能不同。
- **校验**　[图库清单](Resources/gallery.json) 固定 Git 提交、每张图的文件长度和 SHA-256。只接受匹配的 2560 × 1440 JPEG。新图先验证再写入缓存。客户端不会从图库加载可执行代码。
- **网络**　补图向 raw.githubusercontent.com 请求相应的公开 JPEG，GitHub 可见 IP 和图片路径。点击出处或歌曲信息时由浏览器打开第三方网页。没有内置分析服务或账号系统。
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

Windows 版使用 Go 1.23 或更新版本及 Bash，在 macOS 上也能交叉编译。构建会生成 x64、ARM64、x86 三套压缩包，并检查架构和打包内容。

```sh
./Windows/build.sh
```

可选联网测试会取一张未预装的图片。Mac 用 `./check-live.sh` 测试从 1 月末换到 2 月初、预览替换、模拟桌面更新和缓存回读。Go 加载器的联网验证方式见 [Windows 说明](Windows/README.md)。测试使用隔离目录。

发布时，通过 [索引脚本](Tools/index_gallery.py) 将已提交的图库版本和首月素材固定到两个客户端。Mac 端可用 `./Tools/typeset.sh` 重新生成 Windows 文字图集。普通构建直接使用已提交的图集。
