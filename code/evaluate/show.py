import json
import matplotlib.pyplot as plt
import numpy as np

class AccuracyPlotter:
    def __init__(self, json_file):
        # 从文件读取数据
        with open(json_file, 'r', encoding='utf-8') as f:
            self.results = json.load(f)
        
        # 从文件中提取所需的结果
        self.overall_accuracy = self.results['overall_accuracy']
        self.level_accuracies = self.results['level_accuracies']
        self.label_accuracies = self.results['label_accuracies']
        self.label_level_accuracies = self.results['label_level_accuracies']

    def plot(self, output_image='result.png'):
        # 创建图形
        plt.figure(figsize=(15, 10))

        # 绘制整体准确率
        plt.subplot(1, 3, 1)
        plt.barh(list(self.level_accuracies.keys()), list(self.level_accuracies.values()), color='skyblue')
        
        # 添加整体准确率的标注
        plt.axvline(self.overall_accuracy, color='red', linestyle='--', label='Overall Accuracy')
        plt.text(self.overall_accuracy + 0.01, len(self.level_accuracies) - 1, 
                 f'{self.overall_accuracy:.4f}', color='red', fontsize=12, verticalalignment='center')

        plt.xlabel('Accuracy')
        plt.title('Accuracy by Level')
        plt.legend()

        # 绘制不同 Label 的准确率
        plt.subplot(1, 3, 2)
        labels = list(self.label_accuracies.keys())
        accuracies = list(self.label_accuracies.values())
        y_pos = np.arange(len(labels))

        plt.barh(y_pos, accuracies, color='lightgreen')
        plt.yticks(y_pos, labels)
        plt.xlabel('Accuracy')
        plt.title('Accuracy by Label')

        # 绘制 Label 和 Level 的准确率
        plt.subplot(1, 3, 3)
        for label, levels in self.label_level_accuracies.items():
            level_names = list(levels.keys())
            level_values = list(levels.values())
            plt.plot(level_names, level_values, marker='o', label=label)

        plt.xlabel('Level')
        plt.ylabel('Accuracy')
        plt.title('Accuracy by Label and Level')
        plt.legend(title='Labels')
        plt.xticks(rotation=0)

        # 调整图表布局
        plt.tight_layout()

        # 保存图片
        plt.savefig(output_image, dpi=300, bbox_inches='tight')
        plt.show()

# 使用示例
if __name__ == '__main__':
    plotter = AccuracyPlotter('benchmark/data/output/result/qwen/glm4_evaluate_qwen_vl_max_result.json')
    plotter.plot('benchmark/data/output/result/qwen/glm4_evaluate_qwen_vl_max_result.png')
