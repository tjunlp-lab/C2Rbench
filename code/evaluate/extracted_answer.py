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
            #response = task.get('Response', '')
            response = task.get('Response_Answer', '')
            # 尝试依次匹配答案、结论、新答案和英语答案
            patterns = [
            r'答案：{你的答案}\n\n答案：(.+)'
            r'{你的答案}(.+)',
            r'答案：{你的答案}(.+)'
            r'答案：\*\*(.*?)\*\*',     # 匹配 "答案：**" 和 "**" 之间的内容
            r'结论：\*\*(.*?)\*\*',     # 匹配 "结论：**" 和 "**" 之间的内容
            r'答案：(.+)',              # 匹配 "答案：" 后的内容
            r'"答案"：(.+)',   
            r'结论：(.+)',
            r'Answer(.+)',              # 匹配 "Answer" 后的内容
            r'\n\n\*\*Final Answer:\*\*\n\n(.*)',  # 匹配 "\n\n**Final Answer**\n\n" 后的内容
            r'\n\n\*\*Conclusion:\*\*\n\n\(.*\)'  # 匹配 "\n\n**Conclusion**\n\n" 后的内容
            ]
            # 查找匹配项，确保只有第一次匹配才会被选中
            match = next((re.search(pattern, response) for pattern in patterns if re.search(pattern, response)), None)
        
            # 如果找到匹配项，则提取匹配的答案
            if match:
                answer = match.group(1).strip()  # 提取并去除两端的空白字符
                # 检查答案是否是无意义字符（如 ** 或空字符串）
                if answer in ['**', '', '\n', '\r', '\t', ' ','{','{你的答案}']:
                    answer = response  # 如果答案无效，使用原始响应
            else:
                answer = response  # 如果没有找到任何匹配项，保留原始响应
            task['Answer'] = answer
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
    extractor = AnswerExtractor(input_file='data/output/logical_result/deepseekr1_logical_plat_answer.json', 
                                output_file='data/output/logical_result/deepseekr1_logical_plat_extracted_answer.json')
    extractor.process()
