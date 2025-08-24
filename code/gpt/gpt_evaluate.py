from pathlib import Path
import json
import time
from openai import OpenAI

client = OpenAI(
    base_url="https://api.feidaapi.com/v1",
    api_key="xxx"
)

#openai.api_key = "xxx"
#openai.api_base="https://api.feidaapi.com/v1"

# 读取抽取结果的数据
with open('data/output/logical_result/data_logical_R1.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 获取总任务数
total_tasks = len(data)
start_time = time.time()  # 记录开始时间

# 从特定的 Task ID 开始处理
start_task_id = "01001"
start_index = next((i for i, task in enumerate(data) if task['task_id'] == start_task_id), 0)

# 读取现有的结果，如果文件存在
output_file_path = 'data/output/gpt_evaluate_result/logical/gpt4o_evaluate_deepseekr1_web.json'
if Path(output_file_path).exists():
    with open(output_file_path, 'r', encoding='utf-8') as f:
        results = json.load(f)  # 读取现有内容
else:
    results = []

# 遍历每个任务，提取 Final answer 和 Answer
for index in range(start_index, total_tasks):
    task = data[index]
    final_answer = task['Final answer']
    #Extracted_Answer = task['Answer']
    Extracted_Answer = task['Response']
    question = task['Question']
    
    # 打印当前进度
    elapsed_time = time.time() - start_time
    estimated_total_time = (elapsed_time / (index + 1)) * total_tasks
    remaining_time = estimated_total_time - elapsed_time

    print(f"Processing Task {index + 1} of {total_tasks}... Estimated remaining time: {remaining_time:.2f} seconds")
    message_content = (
        "给你一个问题的参考答案和一个需要判断对错的回答，请你首先给出思考过程分析回答的判断对错，最后给出分数。参考答案是完全正确的，如果你认为回答与参考答案语义等价或结论一致即回答正确，分数为1；否则，回答错误，分数为0。注意：请不要回答问题，如果参考答案为选项或数字结果，回答必须答出对应选项或数字结果才给分。请按照分析：{你的分析}\n\n分数：{你的分数}的格式来回复。\n\n"
        f"问题：{question}\n\n"
        f"参考答案：{final_answer}\n\n"
        f"回答：{Extracted_Answer}\n\n"
    )
    print(message_content)
    
    # 发送请求到模型
    success = 0
    while success == 0:
        try:
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": message_content}
                ],
                temperature = 0
            )
            success = 1
        except Exception as e:
            error_message = e.message if hasattr(e, 'message') else str(e)
            if '不安全或敏感' in error_message:
                success = 1
                model_response = '敏感屏蔽'
                print("请求失败：内容不安全或敏感")
            else:   
                print('Error!', e, 'Retrying!')

    # 打印模型的响应
    model_response = response.choices[0].message.content
    print(f"Task ID: {task['task_id']}")
    print(model_response)
    print("-" * 40)

    # 将任务 ID、模型响应和其他字段添加到结果列表中
    result_entry = task.copy()  # 复制原始任务，保留所有字段
    result_entry["Score Response"] = model_response
    results.append(result_entry)
    # 实时保存结果到 JSON 文件
    with open(output_file_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=4)

print("结果已存储")
