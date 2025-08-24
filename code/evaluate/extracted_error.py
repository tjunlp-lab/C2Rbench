import json
import re

class ErrorExtractor:
    def __init__(self, input_file, output_file):
        self.input_file = input_file
        self.output_file = output_file
        self.data = []

    def load_data(self):
        """加载JSON数据"""
        with open(self.input_file, 'r', encoding='utf-8') as f:
            self.data = json.load(f)

    def extract_answers(self):
        results = []
        
        for task in self.data:
            response = task.get('Error Analysis', '')

            # 匹配 'Error Type:' 或 '**Error Type**:' 后的所有内容，包括换行符
            pattern = r'(?:Error Type:|\*\*Error Type\*\*:\s*)(.*)'  # 提取指定部分
            match = re.search(pattern, response, re.DOTALL)

            if match:
                answer = match.group(1).strip()
                # 如果答案是无意义字符，则使用原始响应
                if answer in ['**', '', '\n', '\r', '\t', ' ', '{', '{你的答案}']:
                    answer = response
            else:
                answer = response  # 没有匹配时，保留原始内容

            task['Error Type'] = answer
            results.append(task)
        
        return results

    def save_data(self, results):
        """将结果保存为JSON文件"""
        with open(self.output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=4)

    def process(self):
        """主处理方法"""
        self.load_data()
        results = self.extract_answers()
        self.save_data(results)
        print(f"数据已提取并保存到 {self.output_file}")

# 使用示例
if __name__ == "__main__":
    extractor = ErrorExtractor(input_file='data/error/error4deepseekr1_web_analysis.json', 
                                output_file='data/error/error4deepseekr1_web_analysis_type.json')
    extractor.process()
