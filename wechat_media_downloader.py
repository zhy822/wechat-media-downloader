#!/usr/bin/env python3
"""
微信公众号音视频资源下载器

功能：
- 下载公众号文章中的音频资源
- 支持批量下载
- 自动提取音视频ID

用法:
    python wechat_media_downloader.py <文章URL> [选项]

示例:
    python wechat_media_downloader.py https://mp.weixin.qq.com/s/xxxxx
    python wechat_media_downloader.py https://mp.weixin.qq.com/s/xxxxx -o my_audio
    python wechat_media_downloader.py -f urls.txt
"""

import urllib.request
import re
import os
import sys
import json
import argparse
from urllib.parse import unquote
from datetime import datetime


class WeChatMediaDownloader:
    """公众号音视频资源下载器"""
    
    # 音频ID提取模式
    AUDIO_PATTERNS = [
        r'voice_encode_fileid[=:\s]+["\']([^"\']+)["\']',
        r'"voice_encode_fileid"\s*:\s*"([^"]+)"',
        r'mediaid=([A-Za-z0-9_]+)',
    ]
    
    # 视频ID提取模式
    VIDEO_PATTERNS = [
        r'vid[=:\s]+["\']([^"\']{20,})["\']',
        r'"vid"\s*:\s*"([^"]+)"',
        r'video_id[=:\s]+["\']([^"\']+)["\']',
    ]
    
    def __init__(self, output_dir=None, verbose=False):
        self.output_dir = output_dir or os.path.expanduser("~/Downloads/公众号资源")
        self.verbose = verbose
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        }
        self.download_headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://mp.weixin.qq.com/',
        }
        
        # 创建下载目录
        os.makedirs(self.output_dir, exist_ok=True)
    
    def log(self, msg, level='info'):
        """日志输出"""
        if level == 'debug' and not self.verbose:
            return
        
        symbols = {
            'info': '[*]',
            'success': '[OK]',
            'error': '[FAIL]',
            'warn': '[WARN]',
            'debug': '[DEBUG]'
        }
        colors = {
            'info': '\033[36m',
            'success': '\033[32m',
            'error': '\033[31m',
            'warn': '\033[33m',
            'debug': '\033[90m'
        }
        reset = '\033[0m'
        symbol = symbols.get(level, '[*]')
        color = colors.get(level, '')
        print(f"{color}{symbol}{reset} {msg}")
    
    def fetch_page(self, url):
        """获取页面内容"""
        self.log(f"正在获取页面: {url}")
        try:
            req = urllib.request.Request(url, headers=self.headers)
            with urllib.request.urlopen(req, timeout=30) as response:
                html = response.read().decode('utf-8')
            self.log(f"页面获取成功，长度: {len(html)} 字符", 'success')
            return html
        except Exception as e:
            self.log(f"获取页面失败: {e}", 'error')
            return None
    
    def extract_audio_ids(self, html):
        """提取音频ID"""
        self.log("正在提取音频ID...")
        
        audio_ids = []
        for pattern in self.AUDIO_PATTERNS:
            matches = re.findall(pattern, html)
            audio_ids.extend(matches)
        
        # 去重并过滤
        audio_ids = list(set(audio_ids))
        audio_ids = [aid for aid in audio_ids if len(aid) > 15]
        
        if audio_ids:
            self.log(f"找到 {len(audio_ids)} 个音频", 'success')
            for i, aid in enumerate(audio_ids, 1):
                self.log(f"  {i}. {aid}", 'debug')
        
        return audio_ids
    
    def extract_video_ids(self, html):
        """提取视频ID"""
        self.log("正在提取视频ID...")
        
        video_ids = []
        for pattern in self.VIDEO_PATTERNS:
            matches = re.findall(pattern, html)
            video_ids.extend(matches)
        
        # 去重并过滤
        video_ids = list(set(video_ids))
        video_ids = [vid for vid in video_ids if len(vid) > 15]
        
        if video_ids:
            self.log(f"找到 {len(video_ids)} 个视频", 'success')
        
        return video_ids
    
    def extract_title(self, html):
        """提取文章标题"""
        title_match = re.search(r'<title>([^<]+)</title>', html)
        if title_match:
            name = title_match.group(1).strip()
            name = re.sub(r'[<>:"/\\|?*]', '', name)
            return name[:50] if len(name) > 50 else name
        return None
    
    def download_file(self, url, filepath, media_type='audio'):
        """下载文件"""
        try:
            req = urllib.request.Request(url, headers=self.download_headers)
            with urllib.request.urlopen(req, timeout=120) as response:
                data = response.read()
                with open(filepath, 'wb') as f:
                    f.write(data)
                
                file_size = len(data) / (1024 * 1024)  # MB
                if file_size > 0.01:  # 至少10KB
                    self.log(f"下载成功: {file_size:.2f} MB", 'success')
                    return True, file_size
                else:
                    self.log("文件太小，可能下载失败", 'warn')
                    return False, file_size
        except Exception as e:
            self.log(f"下载失败: {e}", 'error')
            return False, 0
    
    def download_audio(self, url, output_name=None):
        """下载音频"""
        html = self.fetch_page(url)
        if not html:
            return False, 0
        
        audio_ids = self.extract_audio_ids(html)
        if not audio_ids:
            self.log("未找到音频资源", 'warn')
            return False, 0
        
        title = self.extract_title(html) or 'wechat_audio'
        if output_name:
            title = output_name
        
        success_count = 0
        total_size = 0
        
        for i, audio_id in enumerate(audio_ids, 1):
            audio_url = f'https://res.wx.qq.com/voice/getvoice?mediaid={audio_id}'
            
            if len(audio_ids) > 1:
                filename = f"{title}_{i}.mp3"
            else:
                filename = f"{title}.mp3"
            
            filepath = os.path.join(self.output_dir, filename)
            self.log(f"\n[{i}/{len(audio_ids)}] 正在下载音频...")
            self.log(f"  ID: {audio_id}", 'debug')
            
            success, size = self.download_file(audio_url, filepath, 'audio')
            if success:
                success_count += 1
                total_size += size
        
        return success_count > 0, total_size
    
    def download(self, url, output_name=None, media_type='audio'):
        """下载主函数"""
        print("\n" + "=" * 50)
        print("   公众号音视频资源下载器")
        print("=" * 50)
        print(f"文章URL: {url}")
        print(f"输出目录: {self.output_dir}")
        
        if media_type == 'audio' or media_type == 'all':
            success, size = self.download_audio(url, output_name)
        else:
            success, size = False, 0
        
        # 总结
        print("\n" + "=" * 50)
        if success:
            self.log(f"下载完成！文件大小: {size:.2f} MB", 'success')
            print(f"保存目录: {self.output_dir}")
        else:
            self.log("未找到可下载的资源", 'warn')
        print("=" * 50)
        
        return success


def main():
    parser = argparse.ArgumentParser(
        description='公众号音视频资源下载器',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python wechat_media_downloader.py https://mp.weixin.qq.com/s/xxxxx
  python wechat_media_downloader.py https://mp.weixin.qq.com/s/xxxxx -o my_audio
  python wechat_media_downloader.py https://mp.weixin.qq.com/s/xxxxx -d /path/to/save
  python wechat_media_downloader.py -f urls.txt -d ./downloads
        """
    )
    
    parser.add_argument('url', nargs='?', help='公众号文章URL')
    parser.add_argument('-o', '--output', help='输出文件名（不含扩展名）')
    parser.add_argument('-d', '--dir', help='输出目录路径')
    parser.add_argument('-f', '--file', help='从文件读取URL列表（每行一个URL）')
    parser.add_argument('-v', '--verbose', action='store_true', help='显示详细调试信息')
    parser.add_argument('-t', '--type', choices=['audio', 'video', 'all'], default='audio', help='下载类型')
    
    args = parser.parse_args()
    
    # 如果指定了文件，从文件读取URL
    if args.file:
        if not os.path.exists(args.file):
            print(f"[ERROR] 文件不存在: {args.file}")
            sys.exit(1)
        
        with open(args.file, 'r', encoding='utf-8') as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        
        print(f"从文件读取到 {len(urls)} 个URL")
        
        downloader = WeChatMediaDownloader(args.dir, args.verbose)
        
        success_count = 0
        for i, url in enumerate(urls, 1):
            print(f"\n{'#' * 50}")
            print(f"处理第 {i}/{len(urls)} 个")
            if downloader.download(url, None, args.type):
                success_count += 1
        
        print(f"\n{'=' * 50}")
        print(f"批量下载完成！成功 {success_count}/{len(urls)} 个")
        print(f"保存目录: {downloader.output_dir}")
        sys.exit(0 if success_count > 0 else 1)
    
    # 单个URL下载
    if not args.url:
        parser.print_help()
        sys.exit(1)
    
    downloader = WeChatMediaDownloader(args.dir, args.verbose)
    success = downloader.download(args.url, args.output, args.type)
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
