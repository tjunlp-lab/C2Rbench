import json
import re

class AnswerExtractor:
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
            response = task.get('Response', '')
            
            # 先尝试匹配 \n</think>\n\n 后的所有内容
            match = re.search(r'\n</think>(.*)', response, re.DOTALL)
            
            if match:
                answer = match.group(1).strip()
            else:
                answer = response  # 如果没有找到匹配项，保留原始响应

            task['Response_Answer'] = answer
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
    extractor = AnswerExtractor(input_file='data/output/logical_result/deepseek_R1_answer.json', 
                                output_file='data/output/logical_result/deepseek_R1_extracted_response_answer.json')
    extractor.process()
