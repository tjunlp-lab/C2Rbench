import matplotlib.pyplot as plt
import numpy as np

# Data for both models
glm_4_long = {
    "overall_accuracy": 0.3053571428571429,
    "level_accuracies": {
        "1": 0.35119047619047616,
        "2": 0.325,
        "3": 0.1875
    },
    "label_accuracies": {
        "Multimodal": 0.16981132075471697,
        "Logical": 0.4088050314465409,
        "Graph Analysis": 0.18803418803418803,
        "Math": 0.25316455696202533,
        "Science": 0.3037974683544304,
        "File": 0.34285714285714286,
        "Web": 0.28205128205128205,
        "Read": 0.5267857142857143
    },
    "label_level_accuracies": {
        "Multimodal": {
            "1": 0.19047619047619047,
            "2": 0.17142857142857143,
            "3": 0.14893617021276595
        },
        "Logical": {
            "1": 0.47619047619047616,
            "2": 0.4714285714285714,
            "3": 0.2553191489361702
        },
        "Graph Analysis": {
            "1": 0.16666666666666666,
            "2": 0.2,
            "3": 0.2
        },
        "Math": {
            "1": 0.2857142857142857,
            "2": 0.24285714285714285,
            "3": 0.2391304347826087
        },
        "Science": {
            "1": 0.35714285714285715,
            "2": 0.38571428571428573,
            "3": 0.13043478260869565
        },
        "File": {
            "1": 0.40476190476190477,
            "2": 0.37142857142857144,
            "3": 0.17857142857142858
        },
        "Web": {
            "1": 0.42857142857142855,
            "2": 0.21428571428571427,
            "3": 0.0
        },
        "Read": {
            "1": 0.5,
            "2": 0.5428571428571428
        }
    }
}

gemini_1_5_flash = {
    "overall_accuracy": 0.3024085637823372,
    "level_accuracies": {
        "1": 0.34226190476190477,
        "2": 0.3172905525846702,
        "3": 0.20535714285714285
    },
    "label_accuracies": {
        "Multimodal": 0.2138364779874214,
        "Logical": 0.36477987421383645,
        "Graph Analysis": 0.15384615384615385,
        "Math": 0.2974683544303797,
        "Science": 0.2911392405063291,
        "File": 0.3546099290780142,
        "Web": 0.2905982905982906,
        "Read": 0.4642857142857143
    },
    "label_level_accuracies": {
        "Multimodal": {
            "1": 0.30952380952380953,
            "2": 0.18571428571428572,
            "3": 0.1702127659574468
        },
        "Logical": {
            "1": 0.42857142857142855,
            "2": 0.4142857142857143,
            "3": 0.23404255319148937
        },
        "Graph Analysis": {
            "1": 0.14285714285714285,
            "2": 0.17142857142857143,
            "3": 0.0
        },
        "Math": {
            "1": 0.2619047619047619,
            "2": 0.3142857142857143,
            "3": 0.30434782608695654
        },
        "Science": {
            "1": 0.23809523809523808,
            "2": 0.4142857142857143,
            "3": 0.15217391304347827
        },
        "File": {
            "1": 0.42857142857142855,
            "2": 0.36619718309859156,
            "3": 0.21428571428571427
        },
        "Web": {
            "1": 0.47619047619047616,
            "2": 0.2,
            "3": 0.0
        },
        "Read": {
            "1": 0.4523809523809524,
            "2": 0.4714285714285714
        }
    }
}

# Level-wise comparison (for level 1, 2, 3)
levels = ['1', '2', '3']
glm_4_long_levels = [glm_4_long["level_accuracies"][level] for level in levels]
gemini_1_5_flash_levels = [gemini_1_5_flash["level_accuracies"][level] for level in levels]

# Label-wise comparison
labels = list(glm_4_long["label_accuracies"].keys())
glm_4_long_labels = list(glm_4_long["label_accuracies"].values())
gemini_1_5_flash_labels = list(gemini_1_5_flash["label_accuracies"].values())

# Label-level accuracy comparison (for each label and level)
label_level_comparison = {}
for label in labels:
    label_level_comparison[label] = {
        "Glm-4-long": [glm_4_long["label_level_accuracies"][label].get(level, 0) for level in levels],
        "Gemini-1.5-flash": [gemini_1_5_flash["label_level_accuracies"][label].get(level, 0) for level in levels]
    }

# Color palette for label-level comparisons
color_palette = [
    'tab:blue', 'tab:orange', 'tab:green', 'tab:red', 'tab:purple', 
    'tab:brown', 'tab:pink', 'tab:gray'
]

# Create subplots to compare the models with the (1, 1), (1, 2), (2, 1), (2, 2) layout
fig, axs = plt.subplots(2, 2, figsize=(12, 10))

# Plot overall accuracy comparison (subplot (1, 1))
axs[0, 0].bar(['Glm-4-long', 'Gemini-1.5-flash'], [glm_4_long["overall_accuracy"], gemini_1_5_flash["overall_accuracy"]], color=['blue', 'green'])
axs[0, 0].set_title('Overall Accuracy Comparison')
axs[0, 0].set_ylabel('Accuracy')
axs[0, 0].set_ylim([0, 1])
axs[0, 0].grid(True)

# Plot level-wise accuracy comparison (subplot (1, 2))
x = np.arange(len(levels))
width = 0.35  # Width of the bars
axs[0, 1].bar(x - width / 2, glm_4_long_levels, width, label='Glm-4-long', color='blue')
axs[0, 1].bar(x + width / 2, gemini_1_5_flash_levels, width, label='Gemini-1.5-flash', color='green')
axs[0, 1].set_title('Level-wise Accuracy Comparison')
axs[0, 1].set_xticks(x)
axs[0, 1].set_xticklabels(levels)
axs[0, 1].set_ylabel('Accuracy')
axs[0, 1].legend(title='Models')
axs[0, 1].set_ylim([0, 1])
axs[0, 1].grid(True)

# Plot label-wise accuracy comparison (subplot (2, 1))
x_labels = np.arange(len(labels))
axs[1, 0].bar(x_labels - width / 2, glm_4_long_labels, width, label='Glm-4-long', color='blue')
axs[1, 0].bar(x_labels + width / 2, gemini_1_5_flash_labels, width, label='Gemini-1.5-flash', color='green')
axs[1, 0].set_title('Label-wise Accuracy Comparison')
axs[1, 0].set_xticks(x_labels)
axs[1, 0].set_xticklabels(labels, rotation=45, ha='right')
axs[1, 0].set_ylabel('Accuracy')
axs[1, 0].legend(title='Models')
axs[1, 0].set_ylim([0, 1])
axs[1, 0].grid(True)

# Plot label-level accuracy comparison for all 8 labels (subplot (2, 2))
for i, label in enumerate(labels):
    axs[1, 1].plot(levels, label_level_comparison[label]["Glm-4-long"], color=color_palette[i], marker='o', label=f'{label} (Glm-4-long)')
    axs[1, 1].plot(levels, label_level_comparison[label]["Gemini-1.5-flash"], '--', color=color_palette[i], marker='x', label=f'{label} (Gemini-1.5-flash)')
axs[1, 1].set_title('Label-Level Accuracy Comparison')
axs[1, 1].set_xlabel('Level')
axs[1, 1].set_ylabel('Accuracy')
axs[1, 1].legend(title='Models', bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=8)
axs[1, 1].set_ylim([0, 1])
axs[1, 1].grid(True)

# Adjust layout and save the figure
plt.tight_layout()
plt.savefig('data/output/result/model_comparison_withoutquestion.png')
plt.show()
