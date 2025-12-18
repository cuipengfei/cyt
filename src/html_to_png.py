#!/usr/bin/env python3
"""
将 HTML 海报转换为 PNG 图片

使用方法:
1. 安装依赖: uv pip install playwright
2. 安装浏览器: playwright install chromium
3. 运行脚本: python src/html_to_png.py
"""

import asyncio
from pathlib import Path


async def convert_html_to_png(html_path: Path, output_path: Path, width: int = 2160, height: int = 3200):
    """
    将单个 HTML 文件转换为 PNG

    默认 2160px 宽度（@2x Retina），手机上查看文字清晰
    """
    from playwright.async_api import async_playwright

    async with async_playwright() as p:
        # 使用 device_scale_factor=1 确保像素精确
        browser = await p.chromium.launch()
        page = await browser.new_page(
            viewport={'width': width, 'height': height},
            device_scale_factor=1  # 确保 1:1 像素输出
        )

        # 加载本地 HTML 文件
        await page.goto(f'file://{html_path.absolute()}')

        # 等待字体加载
        await page.wait_for_timeout(1000)

        # 获取 poster-container 的实际高度
        container = page.locator('.poster-container')
        box = await container.bounding_box()

        if box and box['height'] > height:
            # 如果内容超出视口，调整视口高度
            await page.set_viewport_size({'width': width, 'height': int(box['height'])})
            await page.wait_for_timeout(500)

        # 截取 poster-container 元素
        await container.screenshot(path=str(output_path))

        await browser.close()
        print(f"✓ 已生成: {output_path.name}")


async def batch_convert(poster_dir: Path):
    """批量转换目录下所有 HTML 文件"""
    html_files = sorted(poster_dir.glob("poster_*.html"))

    if not html_files:
        print("未找到 HTML 文件")
        return

    print(f"找到 {len(html_files)} 个 HTML 文件，开始转换...\n")

    for html_file in html_files:
        png_file = html_file.with_suffix('.png')
        await convert_html_to_png(html_file, png_file)

    print(f"\n✅ 全部完成！共生成 {len(html_files)} 张海报")


def main():
    poster_dir = Path(__file__).parent.parent / "output" / "posters" / "chapter_14"

    if not poster_dir.exists():
        print(f"目录不存在: {poster_dir}")
        return

    asyncio.run(batch_convert(poster_dir))


if __name__ == "__main__":
    main()
