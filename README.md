# C2RBench: A Chinese Complex Reasoning Benchmark for Large Language Models
Large language models (LLMs) have achieved remarkable progress in autonomous reasoning, evolving from basic text processing to sophisticated multimodal reasoning — a critical capability for general-purpose AI assistants. However, existing benchmarks usually fail to adequately capture the intricate multi-step reasoning demands inherent in real-world scenarios.
To bridge this gap, we propose **C²RBench**: a **C**hinese **C**omplex **R**easoning **Bench**mark for evaluating multi-step, multimodal advanced reasoning capabilities of LLMs.
C²RBench comprises **1,115 carefully curated Chinese tasks**, organized into **eight domain-specific subsets**, each meticulously designed to mirror real-world challenges. This hierarchical benchmark features **three difficulty tiers** based on the number of reasoning steps required (**average 8.44 steps per task**), significantly exceeding existing benchmarks in cognitive complexity.
We conduct extensive evaluations on **20 LLMs** (including DeepSeek-R1) and **24 multimodal large language models (MLLMs)**. Results reveal critical performance gaps — for instance, **GPT-4.1 achieves only 52.11% accuracy**, indicating substantial room for improvement.

## Leaderboard (zero-shot)

If you want to submit your model's predictions to our leaderboard, please feel free to contact us via wujunru@tju.edu.cn for more details.

### MLLMs' Performance

| Model | Overall | Level 1 | Level 2 | Level 3 | Multimodal | Logical | Graph Analysis | Math | Science | File Processing | General Knowledge | Reading |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Human Performance | 89.75% | 94.53% | 90.71% | 82.76% | 56.25% | 93.75% | 100.00% | 100.00% | 86.76% | 100.00% | 90.91% | 96.97% |
| Doubao-1-5-thinking-pro-250415 | 65.74% | 70.00% | 67.88% | 56.11% | 32.08% | 83.02% | 47.86% | 89.24% | 69.62% | 70.00% | 45.54% | 83.93% |
| Doubao-1.5-vision-pro-32k | 54.82% | 64.85% | 56.26% | 37.66% | 34.59% | 67.92% | 46.15% | 58.86% | 54.43% | 60.71% | 41.07% | 76.79% |
| GPT-4.1 | 52.11% | 62.73% | 54.30% | 34.35% | 23.90% | 58.49% | 47.86% | 45.57% | 39.87% | 78.57% | 53.57% | 79.46% |
| GPT-4.5-Preview | 48.52% | 56.36% | 51.43% | 32.82% | 23.90% | 57.86% | 44.44% | 44.94% | 40.51% | 60.71% | 49.11% | 75.00% |
| Doubao-vision-pro-32k | 47.50% | 59.39% | 47.01% | 32.22% | 27.04% | 65.41% | 33.04% | 39.24% | 41.77% | 60.71% | 32.48% | 81.25% |
| GPT-4o | 45.00% | 54.85% | 47.19% | 26.36% | 25.16% | 50.94% | 43.59% | 27.22% | 34.18% | 69.29% | 52.68% | 70.54% |
| Gemini 1.5 Pro | 44.02% | 56.67% | 45.19% | 23.85% | 23.27% | 50.31% | 27.35% | 40.51% | 32.91% | 65.71% | 49.11% | 71.43% |
| hunyuan-turbo-vision | 43.48% | 54.85% | 43.92% | 26.78% | 29.56% | 59.75% | 29.91% | 32.28% | 35.44% | 53.57% | 45.54% | 68.75% |
| Kimi-thinking-preview | 42.60% | 53.64% | 46.82% | 23.01% | 6.92% | 69.81% | 39.32% | 26.58% | 31.65% | 61.43% | 43.75% | 71.43% |
| Qwen-VL-max | 38.21% | 47.88% | 40.47% | 19.67% | 18.24% | 44.65% | 34.19% | 27.22% | 33.54% | 58.57% | 39.29% | 58.93% |
| Qwen2-VL-72B-Instruct | 37.59% | 49.09% | 37.21% | 22.59% | 22.64% | 43.40% | 29.06% | 20.25% | 37.34% | 55.00% | 39.29% | 62.50% |
| Moonshot-v1-32k-vision-preview | 37.04% | 49.70% | 37.48% | 20.23% | 24.53% | 35.85% | 38.46% | 20.25% | 28.48% | 58.57% | 36.61% | 64.29% |
| llava-onevision-qwen2-72b-ov-hf | 33.75% | 45.76% | 31.94% | 21.34% | 25.79% | 39.62% | 16.24% | 19.62% | 29.75% | 43.57% | 40.18% | 63.39% |
| GPT-4o-mini | 32.68% | 43.33% | 33.39% | 16.32% | 22.01% | 35.22% | 24.79% | 15.19% | 22.15% | 62.14% | 33.04% | 56.25% |
| GLM-4-Long | 32.32% | 42.12% | 33.39% | 16.32% | 11.95% | 45.28% | 19.66% | 17.09% | 27.85% | 51.43% | 31.25% | 62.50% |
| Gemini 1.5 Flash | 32.23% | 39.70% | 33.76% | 18.41% | 25.79% | 37.11% | 18.80% | 14.56% | 25.32% | 51.43% | 30.36% | 61.61% |
| Llama-3.2-90B-Vision-Instruct | 32.05% | 43.03% | 32.67% | 15.48% | 15.09% | 41.51% | 18.80% | 15.19% | 22.78% | 55.71% | 37.50% | 58.93% |
| GLM-4V-Plus | 31.79% | 39.09% | 33.94% | 16.74% | 21.38% | 35.22% | 23.93% | 18.99% | 30.38% | 45.00% | 33.93% | 52.68% |
| Yi-Vision-V2 | 28.21% | 35.45% | 29.58% | 15.06% | 23.90% | 35.85% | 21.37% | 17.09% | 18.99% | 30.71% | 33.04% | 52.68% |
| Pixtral-12B | 26.34% | 34.55% | 26.50% | 14.64% | 13.21% | 23.90% | 13.68% | 17.09% | 17.09% | 47.14% | 25.89% | 63.39% |
| Qwen2-VL-7B-Instruct | 29.11% | 38.79% | 26.50% | 21.76% | 25.79% | 28.30% | 19.66% | 17.09% | 29.75% | 25.00% | 18.75% | 50.00% |
| Llama-3.2-11B-Vision-Instruct | 23.12% | 30.61% | 20.51% | 18.83% | 25.16% | 21.38% | 13.68% | 14.56% | 14.56% | 35.71% | 23.21% | 41.96% |
| llava-onevision-qwen2-7b-ov-hf | 20.27% | 26.67% | 21.42% | 8.79% | 17.61% | 22.01% | 10.26% | 11.39% | 14.56% | 31.43% | 20.54% | 39.29% |
| Qwen2-VL-2B-Instruct | 15.98% | 17.88% | 17.06% | 10.88% | 17.61% | 18.24% | 17.09% | 9.49% | 17.72% | 13.57% | 12.50% | 23.21% |
### text-only LLMs' Performance
#### Logical subset
| Model | Logical | Level 1 | Level 2 | Level 3 |
|---|---|---|---|---|
| Human Performance | 93.75% | 100.00% | 85.71% | 100.00% |
| DeepSeek-R1 | 76.10% | 90.48% | 77.14% | 61.70% |
| SparkX1 | 72.33% | 83.33% | 70.00% | 65.96% |
| o1-preview | 72.33% | 88.10% | 74.29% | 55.32% |
| Glm-z1-airx | 70.44% | 80.95% | 71.43% | 59.57% |
| QwQ-32B-Preview | 63.52% | 73.81% | 70.00% | 44.68% |
| hunyuan-turbo-latest | 62.26% | 85.71% | 65.71% | 36.17% |
| GLM-Zero-preview | 61.64% | 71.43% | 71.43% | 38.30% |
| Doubao-pro-32k | 61.01% | 83.33% | 62.86% | 38.30% |
| o1-mini | 60.38% | 73.81% | 62.86% | 44.68% |
| Qwen3-235b-a22b | 55.97% | 73.81% | 58.57% | 36.17% |
| Yi-Lightning | 52.83% | 64.29% | 60.00% | 31.91% |
| DeepSeek-V2.5-1210 | 49.69% | 69.05% | 57.14% | 21.28% |
| Ernie-4.0-Turbo-8k | 49.06% | 66.67% | 54.29% | 25.53% |
| DeepSeek-V3 | 49.06% | 66.67% | 52.86% | 27.66% |
| SenseChat-5-1202 | 47.17% | 64.29% | 50.00% | 27.66% |
| Ernie-x1-turbo-32k | 43.40% | 61.90% | 54.29% | 10.64% |
| GPT-4-Turbo | 42.77% | 57.14% | 48.57% | 21.28% |
| Spark4.0 Ultra | 39.62% | 57.14% | 44.29% | 17.02% |
| Moonshot-v1-32k | 38.99% | 45.24% | 48.57% | 19.15% |
| GPT-3.5-Turbo | 29.56% | 35.71% | 35.71% | 14.89% |

#### General Knowledge subset
| Model | General Knowledge | Level 1 | Level 2 | Level 3 |
|---|---|---|---|---|
| Human Performance | 90.91% | 100.00% | 100.00% | 66.67% |
| DeepSeek-R1 | 59.82% | 76.19% | 54.76% | 42.86% |
| DeepSeek-V3 | 54.46% | 64.29% | 54.76% | 39.29% |
| Yi-Lightning | 49.11% | 61.90% | 47.62% | 32.14% |
| Ernie-4.0-Turbo-8k | 45.54% | 71.43% | 30.95% | 28.57% |
| SparkX1 | 43.75% | 54.76% | 38.10% | 35.71% |
| hunyuan-turbo-latest | 42.86% | 57.14% | 40.48% | 25.00% |
| SenseChat-5-1202 | 41.96% | 61.90% | 35.71% | 21.43% |
| Moonshot-v1-32k | 41.07% | 57.14% | 28.57% | 35.71% |
| GLM-Zero-preview | 40.18% | 47.62% | 33.33% | 39.29% |
| DeepSeek-V2.5-1210 | 40.18% | 52.38% | 38.10% | 25.00% |
| Qwen3-235b-a22b | 40.18% | 54.76% | 33.33% | 28.57% |
| o1-mini | 39.29% | 50.00% | 38.10% | 25.00% |
| GPT-4-Turbo | 38.39% | 59.52% | 28.57% | 21.43% |
| QwQ-32B-preview | 37.50% | 50.00% | 28.57% | 32.14% |
| o1-preview | 34.82% | 54.76% | 26.19% | 17.86% |
| Doubao-pro-32k | 34.82% | 54.76% | 26.19% | 17.86% |
| Ernie-x1-turbo-32k | 34.82% | 61.90% | 26.19% | 7.14% |
| Glm-z1-airx | 34.82% | 54.76% | 28.57% | 14.29% |
| Spark4.0 Ultra | 33.93% | 59.52% | 21.43% | 14.29% |
| GPT-3.5-Turbo | 29.46% | 42.86% | 19.05% | 25.00% |

#### Reading subset
| Model | Reading | Level 1 | Level 2 | Level 3 |
|---|---|---|---|---|
| Human Performance | 96.97% | 100.00% | 100.00% | 66.67% |
| Doubao-pro-32k | 82.14% | 80.56% | 81.97% | 86.67% |
| DeepSeek-R1 | 81.25% | 75.00% | 86.89% | 73.33% |
| SparkX1 | 79.46% | 77.78% | 81.97% | 73.33% |
| DeepSeek-V3 | 75.89% | 69.44% | 81.97% | 66.67% |
| o1-mini | 71.43% | 63.89% | 72.13% | 86.67% |
| Ernie-4.0-Turbo-8k | 68.75% | 69.44% | 67.21% | 73.33% |
| Ernie-x1-turbo-32k | 68.75% | 66.67% | 72.13% | 60.00% |
| GLM-Zero-preview | 66.07% | 66.67% | 68.85% | 53.33% |
| Yi-Lightning | 66.07% | 63.89% | 70.49% | 53.33% |
| Glm-z1-airx | 66.07% | 55.56% | 75.41% | 53.33% |
| Qwen3-235b-a22b | 66.07% | 61.11% | 68.85% | 66.67% |
| GPT-4-Turbo | 64.29% | 58.33% | 68.85% | 60.00% |
| o1-preview | 60.71% | 58.33% | 65.57% | 46.67% |
| hunyuan-turbo-latest | 60.71% | 55.56% | 70.49% | 33.33% |
| QwQ-32B-preview | 58.93% | 61.11% | 62.30% | 40.00% |
| SenseChat-5-1202 | 58.04% | 52.78% | 65.57% | 40.00% |
| Moonshot-v1-32k | 57.14% | 50.00% | 59.02% | 66.67% |
| DeepSeek-V2.5-1210 | 56.25% | 44.44% | 60.66% | 66.67% |
| Spark4.0 Ultra | 54.76% | 53.19% | 57.81% | 46.67% |
| GPT-3.5-Turbo | 51.79% | 52.78% | 54.10% | 40.00% |

## Citation
If you find our work useful, please cite our paper:
```
@inproceedings{wu2025c2rbench,
  title={C$^2$RBench: A Chinese Complex Reasoning Benchmark for Large Language Models},
  author={Wu, Junru and Shen, Tianhao and Su, Linxi and Xiong, Deyi},
  booktitle={Findings of the Association for Computational Linguistics: ACL 2025},
  pages={21031--21050},
  year={2025}
}
```