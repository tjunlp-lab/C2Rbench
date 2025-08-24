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
# Labels to iterate over
labels = list(glm_4_long["label_level_accuracies"].keys())
levels = ['1', '2', '3']

# Create a figure with 4 rows and 2 columns layout
fig, axs = plt.subplots(4, 2, figsize=(12, 18))

# Flatten axs for easier iteration
axs = axs.flatten()

# Bar width for each model comparison
bar_width = 0.35
index = np.arange(len(levels))

# Plot each label's comparison in its own subplot
for i, label in enumerate(labels):
    glm_4_long_label_accuracies = [glm_4_long["label_level_accuracies"][label].get(level, 0) for level in levels]
    gemini_1_5_flash_label_accuracies = [gemini_1_5_flash["label_level_accuracies"][label].get(level, 0) for level in levels]
    
    # Create bar plots
    axs[i].bar(index - bar_width/2, glm_4_long_label_accuracies, bar_width, label=f'Glm-4-long ({label})', color='blue')
    axs[i].bar(index + bar_width/2, gemini_1_5_flash_label_accuracies, bar_width, label=f'Gemini-1.5-flash ({label})', color='green')

    axs[i].set_title(f'{label} - Label-Level Accuracy Comparison')
    axs[i].set_xlabel('Level')
    axs[i].set_ylabel('Accuracy')
    axs[i].set_xticks(index)
    axs[i].set_xticklabels(levels)
    axs[i].set_ylim([0, 1])
    axs[i].grid(True)
    axs[i].legend(title='Models')

# Adjust layout and save the figure
plt.tight_layout()
plt.savefig('data/output/result/model_comparison_withoutquestion_per_label_bar_4x2.png')
plt.show()
