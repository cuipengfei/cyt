"""
PDF 处理工具集
用于提取 PDF 章节、转换为图片、OCR 识别等
"""
from pypdf import PdfReader, PdfWriter
from pdf2image import convert_from_path
import pytesseract
from pathlib import Path


def get_pdf_info(pdf_path: str) -> dict:
    """获取 PDF 基本信息"""
    reader = PdfReader(pdf_path)
    info = {
        "total_pages": len(reader.pages),
        "metadata": reader.metadata,
        "has_outline": bool(reader.outline)
    }
    return info


def extract_pages(pdf_path: str, start_page: int, end_page: int, output_path: str) -> str:
    """
    提取 PDF 指定页码范围

    Args:
        pdf_path: 源 PDF 路径
        start_page: 起始页码（1-based）
        end_page: 结束页码（1-based，包含）
        output_path: 输出 PDF 路径

    Returns:
        输出文件路径
    """
    reader = PdfReader(pdf_path)
    writer = PdfWriter()

    for i in range(start_page - 1, end_page):
        writer.add_page(reader.pages[i])

    with open(output_path, "wb") as f:
        writer.write(f)

    return output_path


def pdf_to_images(pdf_path: str, output_dir: str, dpi: int = 150,
                  first_page: int = None, last_page: int = None) -> list:
    """
    将 PDF 转换为图片

    Args:
        pdf_path: PDF 文件路径
        output_dir: 输出目录
        dpi: 分辨率
        first_page: 起始页码（可选）
        last_page: 结束页码（可选）

    Returns:
        生成的图片路径列表
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    kwargs = {"dpi": dpi}
    if first_page:
        kwargs["first_page"] = first_page
    if last_page:
        kwargs["last_page"] = last_page

    images = convert_from_path(pdf_path, **kwargs)

    output_paths = []
    for i, img in enumerate(images):
        page_num = (first_page or 1) + i
        output_path = output_dir / f"page_{page_num:03d}.png"
        img.save(output_path, "PNG")
        output_paths.append(str(output_path))

    return output_paths


def ocr_image(image_path: str, lang: str = "chi_sim") -> str:
    """
    对图片进行 OCR 识别

    Args:
        image_path: 图片路径
        lang: 语言代码（chi_sim=简体中文, chi_tra=繁体中文, eng=英文）

    Returns:
        识别的文本
    """
    from PIL import Image
    img = Image.open(image_path)
    text = pytesseract.image_to_string(img, lang=lang)
    return text


def pdf_to_markdown(pdf_path: str, output_path: str, lang: str = "chi_sim",
                    dpi: int = 200) -> str:
    """
    将扫描版 PDF 转换为 Markdown（通过 OCR）

    Args:
        pdf_path: PDF 文件路径
        output_path: 输出 Markdown 路径
        lang: OCR 语言
        dpi: 转换分辨率

    Returns:
        输出文件路径
    """
    images = convert_from_path(pdf_path, dpi=dpi)

    markdown_content = ""
    for i, image in enumerate(images):
        print(f"正在 OCR 第 {i+1}/{len(images)} 页...")
        text = pytesseract.image_to_string(image, lang=lang)
        markdown_content += f"---\n\n## 第 {i+1} 页\n\n{text}\n\n"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(markdown_content)

    return output_path


if __name__ == "__main__":
    # 示例用法
    import sys

    if len(sys.argv) < 2:
        print("用法: python pdf_utils.py <pdf_path>")
        print("      python pdf_utils.py <pdf_path> --info")
        print("      python pdf_utils.py <pdf_path> --extract <start> <end> <output>")
        sys.exit(1)

    pdf_path = sys.argv[1]

    if "--info" in sys.argv:
        info = get_pdf_info(pdf_path)
        print(f"总页数: {info['total_pages']}")
        print(f"有目录: {info['has_outline']}")
    elif "--extract" in sys.argv:
        idx = sys.argv.index("--extract")
        start = int(sys.argv[idx + 1])
        end = int(sys.argv[idx + 2])
        output = sys.argv[idx + 3]
        extract_pages(pdf_path, start, end, output)
        print(f"已提取第 {start}-{end} 页到 {output}")
