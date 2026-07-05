---
name: wechat-media-downloader
description: 微信公众号音视频资源下载器 - 从公众号文章中提取并下载音频资源
keywords:
  - "微信公众号"
  - "wechat"
  - "音频下载"
  - "公众号音频"
  - "mp3"
  - "media download"
---

# 微信公众号音视频资源下载器

从微信公众号文章中提取并下载音频、视频资源的命令行工具。

## 功能特点

- ✅ 纯 Python 标准库实现，无需安装额外依赖
- ✅ 支持批量下载（从文件读取URL列表）
- ✅ 自动提取音频/视频ID
- ✅ 支持自定义输出目录和文件名
- ✅ 跨平台支持（Windows / macOS / Linux）

## 安装

### 方式一：使用 npx skills（推荐）

```bash
npx skills add <your-github-username>/skills@wechat-media-downloader
```

### 方式二：手动安装

```bash
# 克隆仓库
git clone https://github.com/<your-github-username>/skills.git
cd skills/wechat-media-downloader

# 直接运行
python wechat_media_downloader.py --help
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
```

### 命令行选项

```bash
python wechat_media_downloader.py --help

选项:
  -h, --help            显示帮助信息
  -o, --output          输出文件名（不含扩展名）
  -d, --dir             输出目录路径
  -f, --file            从文件读取URL列表
  -v, --verbose         显示详细调试信息
  -t, --type            下载类型: audio(默认) / video / all
```

## 使用示例

当用户说"帮我下载这个公众号文章的音频"时，可以：

1. 提取文章URL
2. 运行下载器：
   ```bash
   python /path/to/wechat_media_downloader.py <URL>
   ```
3. 返回下载的文件路径

## 技术原理

1. **获取页面**: 使用 urllib 请求公众号文章页面
2. **提取ID**: 通过正则表达式从HTML中提取音视频ID
3. **下载资源**: 使用提取的ID构建下载URL，携带 Referer 头下载

微信音频下载URL格式：
```
https://res.wx.qq.com/voice/getvoice?mediaid={audio_id}
```

## 注意事项

- 部分文章需要微信内打开才能加载完整内容
- 下载的资源仅供个人学习使用，请遵守版权法律法规
- 视频下载功能正在开发中

## 常见问题

**Q: 下载失败，提示"未找到资源"？**

A: 可能原因：
1. 文章不存在或已失效
2. 文章没有音频/视频内容
3. 部分文章需要微信内打开才能加载完整内容

**Q: 下载的音频只有几KB？**

A: 这通常表示下载失败。可以尝试使用 `-v` 参数查看详细信息。

## 作者

由 QClaw Agent 创建

## License

MIT
