# 公众号音视频资源下载器

从微信公众号文章中提取并下载音频、视频资源的命令行工具。

## 功能特点

- ✅ 纯 Python 标准库实现，无需安装额外依赖
- ✅ 支持批量下载（从文件读取URL列表）
- ✅ 自动提取音频/视频ID
- ✅ 支持自定义输出目录和文件名
- ✅ 跨平台支持（Windows / macOS / Linux）

## 安装

### 方式一：直接运行

```bash
# 克隆或下载项目后直接运行
cd wechat-media-downloader
python wechat_media_downloader.py --help
```

### 方式二：安装为命令行工具

```bash
# Linux/macOS
chmod +x wechat_media_downloader.py
sudo ln -s $(pwd)/wechat_media_downloader.py /usr/local/bin/wechat-downloader

# Windows: 添加到 PATH
```

## 使用方法

### 基本用法

```bash
# 下载单个音频
python wechat_media_downloader.py https://mp.weixin.qq.com/s/xxxxx

# 指定输出文件名
python wechat_media_downloader.py https://mp.weixin.qq.com/s/xxxxx -o my_audio

# 指定输出目录
python wechat_media_downloader.py https://mp.weixin.qq.com/s/xxxxx -d ~/Music/wechat
```

### 批量下载

```bash
# 从文件读取URL列表
python wechat_media_downloader.py -f urls.txt

# 文件格式（每行一个URL，#开头为注释）
# urls.txt
https://mp.weixin.qq.com/s/xxxxx1
https://mp.weixin.qq.com/s/xxxxx2
# https://mp.weixin.qq.com/s/xxxxx3  # 注释行会被忽略
```

### 完整选项

```bash
python wechat_media_downloader.py --help

# 输出:
# 选项:
#   -h, --help            显示帮助信息
#   -o, --output          输出文件名（不含扩展名）
#   -d, --dir             输出目录路径
#   -f, --file            从文件读取URL列表
#   -v, --verbose         显示详细调试信息
#   -t, --type            下载类型: audio(默认) / video / all
```

## 项目结构

```
wechat-media-downloader/
├── wechat_media_downloader.py  # 主程序
├── README.md                   # 说明文档
├── urls_example.txt            # URL列表示例
└── config.json                 # 配置文件（可选）
```

## 配置文件

可以在项目目录下创建 `config.json` 自定义默认设置：

```json
{
    "output_dir": "~/Downloads/公众号资源",
    "default_type": "audio",
    "headers": {
        "User-Agent": "自定义User-Agent"
    }
}
```

## 常见问题

### Q: 下载失败，提示"未找到资源"？

A: 可能原因：
1. 文章不存在或已失效
2. 文章没有音频/视频内容
3. 部分文章需要微信内打开才能加载完整内容

### Q: 下载的音频只有几KB？

A: 这通常表示下载失败，服务器返回了错误页面。可以尝试：
1. 使用 `-v` 参数查看详细信息
2. 检查网络连接
3. 稍后重试

### Q: 支持视频下载吗？

A: 当前版本主要支持音频下载，视频下载功能正在开发中。

## 技术原理

1. **获取页面**: 使用 urllib 请求公众号文章页面
2. **提取ID**: 通过正则表达式从HTML中提取音视频ID
3. **下载资源**: 使用提取的ID构建下载URL，携带 Referer 头下载

微信音频下载URL格式：
```
https://res.wx.qq.com/voice/getvoice?mediaid={audio_id}
```

## 免责声明

本工具仅供学习交流使用，请勿用于商业用途或侵犯他人版权。下载的内容请遵守相关法律法规和平台协议。

## License

MIT License
