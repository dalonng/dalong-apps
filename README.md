# dalong-apps

BeatSense（心律感知）的多语言静态站点。Railway 监听 `main`，通过 Docker 和 Caddy 直接发布 `public/`。页面无需 JavaScript。

| 路径 | 页面 |
| --- | --- |
| `/` | 产品介绍、个人基线与 7 天 / 30 天趋势示例 |
| `/support/` | 快速上手、常见问题与支持邮箱 |
| `/privacy/` | 健康数据、权限管理、本机存储及诊断日志说明 |

页面右上角的语言菜单会打开当前页面的对应译本。简体中文沿用上表路径，其他语言加前缀，例如 [英文技术支持](https://dalonng.com/en/support/) 和 [日文隐私政策](https://dalonng.com/ja/privacy/)。每个页面都有独立网址、`lang`、`canonical` 和 `hreflang`。语言由网址决定，不写 Cookie，也不按浏览器偏好自动跳转。

| 语言 | 首页 |
| --- | --- |
| 简体中文 | `/` |
| 繁體中文 | `/zh-hant/` |
| English | `/en/` |
| Deutsch | `/de/` |
| Español | `/es/` |
| Français | `/fr/` |
| 日本語 | `/ja/` |
| 한국어 | `/ko/` |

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

修改 `site/locales/*.json` 中的文案、`site/` 中的 HTML 和 SVG 模板，或共享样式 `public/styles.css` 后，在仓库根目录运行以下命令。只用 Python 3 标准库。把生成结果与源文件一起提交，Docker 镜像只包含静态站点和 Caddy 配置。

```sh
python3 site/render.py
python3 site/render.py --check
```

- 生成器校验各语言的键和标记，生成 24 个页面和 24 份本地化 SVG。检查模式只读，文件缺失或内容过期时返回非零状态。样式表或本地化 SVG 内容变更会更新页面引用的版本参数。
- 新语言需同步 `site/render.py` 的 `LOCALES` 和对应语言文件。文案中的方括号标记用于换行、日期和链接，`{email}` 由生成器替换为邮件链接。
- `public/assets/beatsense.svg` 来自 BeatSense 的 LaunchMark。手机界面和两张趋势图均使用示例数据，未使用个人健康记录。
- 趋势图使用同一组记录的最近 7 天和 30 天。调整曲线时同步核对平均值、个人基线、常见范围及图片替代文本。
- 支持邮箱和站点域名在 `site/render.py` 集中设置。发布前按实际版本核对健康权限、诊断服务和数据保留政策。
