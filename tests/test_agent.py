import pytest
from agent import FixedAssetsAgent
from extractors import PDFExtractor, SectionLocator, TableParser

class TestFixedAssetsAgent:
    """
    测试 FixedAssetsAgent
    """
    
    def setup_method(self):
        """测试前的准备"""
        self.agent = FixedAssetsAgent()
    
    def test_agent_initialization(self):
        """测试 Agent 初始化"""
        assert self.agent is not None
        assert self.agent.pdf_extractor is not None
        assert self.agent.section_locator is not None
        assert self.agent.table_parser is not None
        assert self.agent.value_extractor is not None
    
    def test_section_locator(self):
        """测试章节定位器"""
        locator = SectionLocator()
        
        test_text = """
        第一部分 合并财务报表项目注释
        
        (五) 固定资产
        
        项目 | 期末余额
        房屋建筑物 | 100
        
        合计 | 1000
        """
        
        start, end = locator.locate_fixed_assets(test_text)
        assert start >= 0
        assert end > start

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
