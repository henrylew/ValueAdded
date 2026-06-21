from pdfminer.high_level import extract_text, extract_pages
from pdfminer.layout import LAParams, LTTextBox
from pathlib import Path
from typing import Dict, List, Tuple
from utils.logger import get_logger

logger = get_logger(__name__)

class PDFExtractor:
    """
    PDF 文本提取器
    使用 pdfminer.six 库提取 PDF 中的文本内容
    """
    
    def __init__(self):
        self.logger = logger
    
    def extract_text(self, pdf_path: str, page_numbers: List[int] = None) -> str:
        """
        从 PDF 提取全部文本
        
        Args:
            pdf_path: PDF 文件路径
            page_numbers: 指定页码（可选），从 0 开始
        
        Returns:
            str: 提取的文本
        """
        try:
            if not Path(pdf_path).exists():
                raise FileNotFoundError(f"文件不存在: {pdf_path}")
            
            self.logger.info(f"开始提取 PDF 文本: {pdf_path}")
            text = extract_text(pdf_path, page_numbers=page_numbers)
            self.logger.info(f"提取完成，共 {len(text)} 字符")
            return text
        except Exception as e:
            self.logger.error(f"提取文本失败: {e}")
            raise
    
    def extract_with_layout(self, pdf_path: str) -> List[Dict]:
        """
        提取 PDF 内容并保留布局信息
        
        Args:
            pdf_path: PDF 文件路径
        
        Returns:
            List[Dict]: 每页的内容及坐标信息
        """
        try:
            self.logger.info(f"开始提取 PDF 布局: {pdf_path}")
            pages_data = []
            
            for page_num, page_layout in enumerate(extract_pages(pdf_path, laparams=LAParams())):
                page_data = {
                    'page_num': page_num + 1,
                    'elements': []
                }
                
                for element in page_layout:
                    if isinstance(element, LTTextBox):
                        page_data['elements'].append({
                            'text': element.get_text().strip(),
                            'x0': element.x0,
                            'y0': element.y0,
                            'x1': element.x1,
                            'y1': element.y1,
                        })
                
                pages_data.append(page_data)
            
            self.logger.info(f"提取完成，共 {len(pages_data)} 页")
            return pages_data
        except Exception as e:
            self.logger.error(f"提取布局失败: {e}")
            raise
    
    def get_page_count(self, pdf_path: str) -> int:
        """
        获取 PDF 总页数
        
        Args:
            pdf_path: PDF 文件路径
        
        Returns:
            int: 页数
        """
        try:
            pages_data = self.extract_with_layout(pdf_path)
            return len(pages_data)
        except Exception as e:
            self.logger.error(f"获取页数失败: {e}")
            return 0
