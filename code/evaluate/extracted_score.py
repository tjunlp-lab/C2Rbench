import json
import re
from pathlib import Path

class ScoreExtractor:
    def __init__(self, input_file_path: str, output_file_path: str):
        self.input_file_path = input_file_path
        self.output_file_path = output_file_path
        self.score_pattern = re.compile(r'分数：([0-1](?:\.5)?)')  # Regex pattern for score extraction
        self.new_results = []
        self.total_score = 0.0
        self.score_count = 0

    def check_file_exists(self):
        """检查输入文件是否存在。"""
        if not Path(self.input_file_path).exists():
            raise FileNotFoundError(f"输入文件 {self.input_file_path} 不存在。")

    def read_data(self):
        """从输入文件中读取 JSON 数据。"""
        with open(self.input_file_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def extract_scores(self, data):
        """从模型响应中提取分数。"""
        for entry in data:
            # 尝试获取 "Score Response" 字段，如果没有则返回空字符串
            model_response = entry.get("Score Response", "")
            # 如果 model_response 不是字符串，则转换为字符串
            if not isinstance(model_response, (str, bytes)):
                model_response = str(model_response)
            # 使用正则表达式搜索分数
            match = self.score_pattern.search(model_response)
            score = float(match.group(1)) if match else 0.0  # 如果未匹配到则分数设为 0.0
            
            entry["Score"] = score
            self.total_score += score
            self.score_count += 1
            
            self.new_results.append(entry)

    def save_results(self):
        """将包含分数的新数据保存到输出文件。"""
        with open(self.output_file_path, 'w', encoding='utf-8') as f:
            json.dump(self.new_results, f, ensure_ascii=False, indent=4)

    def process(self):
        """主处理方法。"""
        self.check_file_exists()
        data = self.read_data()
        self.extract_scores(data)
        self.save_results()


# Example usage
input_file_path = 'data/output/gpt_evaluate_result/logical/gpt4o_evaluate_deepseekr1_web.json'
output_file_path = 'data/output/gpt_evaluate_result/logical/gpt4o_evaluate_deepseekr1_web_scores.json'
extractor = ScoreExtractor(input_file_path, output_file_path)
extractor.process()
print("已存储")
