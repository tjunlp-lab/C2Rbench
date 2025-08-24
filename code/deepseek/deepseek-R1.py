import openai
import json
import os
from openai import OpenAI
# Set the API key for OpenAI
client = OpenAI(
    api_key="xxx", 
    base_url="https://api.deepseek.com/v1",
)
#openai.api_key = "xxx"
#openai.api_base = "https://api.deepseek.com/v1"  # Ensure this endpoint is correct for Deepseek
data = "data/data_logical.json"
output_path = 'data/output/logical_result/deepseekr1_logical_plat_answer_155.json'
start_task_id = "02154"

def ensure_output_file_exists(file_path):
    """确保输出文件存在，如果不存在则创建"""
    if not os.path.exists(file_path):
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump([], f, ensure_ascii=False)


def append_to_json_file(file_path, new_data):
    """追加数据到 JSON 文件"""
    ensure_output_file_exists(file_path)
    with open(file_path, 'r+', encoding='utf-8') as f:
        # 加载现有数据
        try:
            existing_data = json.load(f)
        except json.JSONDecodeError:
            existing_data = []
        # 添加新数据
        existing_data.extend(new_data)
        # 清空文件并重新写入
        f.seek(0)
        f.truncate()
        json.dump(existing_data, f, ensure_ascii=False, indent=2)
   
def process_tasks(tasks_json, completed_tasks,start_task_id):
    for id, task in enumerate(tasks_json):
        task_id = task.get("task_id")
        if task_id < start_task_id:
            continue
        if any(t.get("task_id") == task_id for t in completed_tasks):
            print(f"Skipping already processed task {task_id}")
            continue

        print(f"Processing task {task_id}")
        question = task.get("Question")
        
        prompt = "给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{你的分析}\n\n答案：{你的答案}的格式来回复。\n\n"
        task_input = f"{prompt}问题：{question}\n"
        
        input_text = task_input
        print("input_text:",input_text)
        messages = [{"role": "user", "content": input_text}]
        print(messages)
        success = 0
        retry_counter = 0
        max_retries = 1000

        while success == 0:
            try:
                response = client.chat.completions.create(
                    model="deepseek-reasoner",  # Ensure this model is available on Deepseek
                    messages=messages,
                    stream=False,
                    #temperature=0.0
                )
                print(response)
                tasks_json[id]["Reasoing Response"] = response.choices[0].message.reasoning_content
                tasks_json[id]["Response"] = response.choices[0].message.content
                success = 1

            except Exception as e:
                print(f"Error processing task {id}: {e}")
                retry_counter += 1
                if retry_counter >= max_retries:
                    print(f"Max retries reached for task {id}. Skipping.")
                    tasks_json[id]["Response"] = "Max retries reached. Task skipped."
                    break 
        print(tasks_json[id]["Response"])
        completed_tasks.append(task)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(completed_tasks, f, ensure_ascii=False, indent=2)

ensure_output_file_exists(output_path)
with open(output_path, 'r', encoding='utf-8') as f:
    completed_tasks = json.load(f) if os.path.getsize(output_path) > 0 else []

with open(data, 'r', encoding='utf-8') as f:
    tasks_json = json.load(f)

process_tasks(tasks_json, completed_tasks, start_task_id)
print("deepseekv3回答完毕")


