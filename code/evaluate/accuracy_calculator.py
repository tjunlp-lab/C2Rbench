import json
from collections import defaultdict

class AccuracyCalculator:
    def __init__(self, json_file):
        with open(json_file, 'r', encoding='utf-8') as f:
            self.data = json.load(f)
        
        # 初始化
        self.results = [item['Score'] for item in self.data]  # 从列表中提取所有分数
        self.levels = defaultdict(list)
        self.labels = defaultdict(list)
        self.labels_levels = defaultdict(list)

        # 根据 level 和 label 分类分数
        for item in self.data:
            score = item['Score']
            level = item['Level']
            label = item['Label']
            self.levels[level].append(score)
            self.labels[label].append(score)
            # 按 (label, level) 存储分数
            self.labels_levels[(label, level)].append(score)

    def calculate_overall_accuracy(self):
        correct_count = sum(1 for score in self.results if score >= 0.5)  # 假设 0.5 是准确率的阈值
        total_count = len(self.results)
        return correct_count / total_count if total_count > 0 else 0.0

    def calculate_level_accuracies(self):
        accuracies = {}
        for level, scores in self.levels.items():
            correct_count = sum(1 for score in scores if score >= 0.5)
            total_count = len(scores)
            accuracies[level] = correct_count / total_count if total_count > 0 else 0.0
        return accuracies

    def calculate_label_accuracies(self):
        accuracies = {}
        for label, scores in self.labels.items():
            correct_count = sum(1 for score in scores if score >= 0.5)
            total_count = len(scores)
            accuracies[label] = correct_count / total_count if total_count > 0 else 0.0
        return accuracies

    def calculate_label_level_accuracies(self):
        accuracies = defaultdict(dict)  # 使用 defaultdict 来确保每个 label 的字典存在

        # 遍历每个 (label, level) 组合并按 level 顺序处理
        for (label, level), scores in self.labels_levels.items():
            correct_count = sum(1 for score in scores if score >= 0.5)
            total_count = len(scores)
            accuracies[label][str(level)] = correct_count / total_count if total_count > 0 else 0.0

        # 确保每个 label 的字典按 level 排序
        for label in accuracies:
            accuracies[label] = dict(sorted(accuracies[label].items()))

        return accuracies

    def calculate_final_results(self):
        overall_accuracy = self.calculate_overall_accuracy()
        level_accuracies = self.calculate_level_accuracies()
        label_accuracies = self.calculate_label_accuracies()
        label_level_accuracies = self.calculate_label_level_accuracies()

        final_results = {
            "results": self.results,
            "overall_accuracy": overall_accuracy,
            "level_accuracies": level_accuracies,
            "label_accuracies": label_accuracies,
            "label_level_accuracies": label_level_accuracies
        }

        return final_results

    def save_results_to_file(self, final_results, output_file):
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(final_results, f, ensure_ascii=False, indent=4)

# 使用示例
calculator = AccuracyCalculator('data/output/gpt_evaluate_result/logical/gpt4o_evaluate_deepseekr1_web_scores.json')
final_results = calculator.calculate_final_results()
calculator.save_results_to_file(final_results, 'data/output/gpt_evaluate_result/logical/gpt4o_evaluate_deepseekr1_web_result.json')
print(final_results)
