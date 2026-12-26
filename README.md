# dalong-apps

BeatSense（心律感知）的简体中文静态站点。直接发布 `public/`，无需前端构建或安装依赖。

| 路径 | 页面 |
| --- | --- |
| `/` | 产品介绍、个人基线与 7 天 / 30 天趋势示例 |
| `/support/` | 快速上手、常见问题与支持邮箱 |
| `/privacy/` | 健康数据、权限管理、本机存储及诊断日志说明 |

## 本地预览

在仓库根目录运行以下命令，访问 [本地首页](http://127.0.0.1:8080/)。

```sh
python3 -m http.server 8080 --bind 127.0.0.1 --directory public
```

使用 Caddy 2 可以同时验证压缩、响应头和目录重定向。

```sh
caddy validate --config Caddyfile
BIND_ADDRESS=127.0.0.1 caddy run --config Caddyfile
```

## 容器

```sh
docker build -t dalong-apps .
docker run --rm -p 127.0.0.1:8080:8080 dalong-apps
```

Caddy 默认监听 `0.0.0.0:8080`，支持用 `PORT` 覆盖容器内端口。生产环境由上游代理提供 HTTPS。站内链接以域名根路径为基准。

## 内容维护

- `public/assets/beatsense.svg` 来自 BeatSense 的 LaunchMark。手机界面和两张趋势图均使用示例数据，未使用个人健康记录。
- 趋势图使用同一组记录的最近 7 天和 30 天。调整曲线时同步核对平均值、个人基线、常见范围及图片替代文本。
- 更改支持邮箱时同步检查三页的邮件链接。发布前按实际版本核对健康权限、诊断服务和数据保留政策。
