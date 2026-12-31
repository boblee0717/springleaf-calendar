# 国内只读镜像

在已有的国内服务器上用磁盘存放静态文件，由[开源 Caddy](https://github.com/caddyserver/caddy/blob/master/LICENSE) 提供匿名 HTTPS 下载。GitHub 继续作为发布源和备用下载入口。准备脚本只在本地生成文件，不申请域名，不上传，也不启动服务。

## 准备公开目录

在仓库根目录执行。以下示例假设图库分支的 `art/` 和已发布的六个 ZIP、`update.json` 均已下载。输入可以放在任意本地路径。验签工具只用仓库里的公钥，**不要把签名私钥放到镜像服务器**。

```sh
mkdir -p build
go build -o build/manifest Tools/release/main.go
python3 Deploy/mirror.py --art-dir ../gallery-v1/art \
  --release-dir ../Release-2.3.0 --output build/mirror-public
```

只验证并复制图片时，用 `--art-only` 替换 `--release-dir ../Release-2.3.0`。输出位置使用空目录或上次生成的专用目录。脚本按 [gallery.json](../Resources/gallery.json) 核对 395 张图片的长度和 SHA-256。完整模式还会调用 `build/manifest -verify` 核对 Ed25519 签名及六个包。只复制清单中的文件，同路径文件必须字节一致。最后在同一文件系统内原子替换 `update.json`，并拒绝回退到旧版本。请串行执行，使用支持硬链接和原子重命名的本地磁盘。

| 对外路径 | 内容 |
|---|---|
| `/art/<图库提交号>/<图片名>.jpg` | 按需读取的单张插画 |
| `/releases/v2.3.0/<包名>.zip` | 对应平台的应用包 |
| `/update.json` | 最新版本的签名清单 |

## 部署

1. 使用专用域名，解析到国内服务器。上线前按服务商和地区要求核实备案及接入条件，例如[腾讯云的大陆备案说明](https://cloud.tencent.com/document/product/243/37402)。软件开源，主机、带宽和流量仍可能计费。建议设置流量预警，并监控图片、更新清单和大文件的下载成功率。
2. 将 [Caddyfile](Caddyfile) 中的 `mirror.example.com` 替换为实际域名。用 `caddy validate --config Deploy/Caddyfile --adapter caddyfile` 检查配置。按 [Caddy 自动 HTTPS 说明](https://caddyserver.com/docs/automatic-https) 配置 DNS、证书以及 80 和 443 端口。不要关闭客户端 TLS 验证。
3. 将生成目录内的 `art/` 和 `releases/` 同步到 `/srv/springleaf/`，保留旧版本路径。校验后再把 `update.json` 以临时文件送到目标磁盘，最后原子改名。若镜像机本地直接执行准备脚本，可以直接指定专用输出目录。不要把仓库、私钥、临时构建目录或其他文件放入站点根目录。Caddy 进程仅需对该目录有读取权限。[静态服务配置](https://caddyserver.com/docs/caddyfile/directives/file_server)只开放白名单的 GET 和 HEAD，不列目录，不做图像压缩、重编码或登录跳转。若有 CDN，不得缓存 `update.json`。
4. 客户端可选配置一个 UTF-8 纯文本文件 `mirror.txt`，唯一一行写 `https://mirror.example.com` 并替换成实际域名。不带端口、路径、查询参数或账号。Mac 放在 `~/Library/Application Support/朝夕画历/`；Windows 放在 `%LOCALAPPDATA%\SpringLeaf\`。重开应用后使用。删除配置并重启可恢复 GitHub。受限屏保进程可能看不到用户配置。

## 自测

在仓库根目录把下列示例域名换成实际域名后执行。只准备了图库时跳过清单和安装包检查。

```sh
base=https://mirror.example.com
rev=$(python3 -c 'import json; print(json.load(open("Resources/gallery.json"))["baseURL"].split("/")[-3])')
curl -fsS "$base/art/$rev/bridge.jpg" -o build/check.jpg
cmp build/check.jpg "build/mirror-public/art/$rev/bridge.jpg"
curl -fsS "$base/update.json" -o build/check.json
cmp build/check.json build/mirror-public/update.json
curl -fsSI "$base/releases/v2.3.0/SpringLeaf-Windows7-x64.zip"
curl -sS -o /dev/null -w '%{http_code}\n' "$base/.git/config"
```

前两次比对应成功，ZIP 应返回 200，最后一个请求应返回 404。再用不同运营商的真实网络检查首次加载、离线缓存与更新下载。镜像能改善入口可达性，单机故障、流量耗尽或证书过期仍会造成中断。
