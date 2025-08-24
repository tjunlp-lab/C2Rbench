from pathlib import Path
import json
import time
from openai import OpenAI

client = OpenAI(
    base_url="https://api.feidaapi.com/v1",
    api_key="sk-zMm38gMPMWVrM1HMl1b88n7689fj4JW5dfuHx8hELqDehYjq"
)

#openai.api_key = "sk-mwWoPiCiu0C7eNWO5QiZsLH8MKbILDgZ64GMRafs4HFA5Qnm"
#openai.api_base="https://api.feidaapi.com/v1"

# 读取抽取结果的数据
with open('data/error/error4deepseekr1_web.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 获取总任务数
total_tasks = len(data)
start_time = time.time()  # 记录开始时间

# 从特定的 Task ID 开始处理
start_task_id = "01001"
start_index = next((i for i, task in enumerate(data) if task['task_id'] == start_task_id), 0)

# 读取现有的结果，如果文件存在
output_file_path = 'data/error/error4deepseekr1_web_analysis.json'
if Path(output_file_path).exists():
    with open(output_file_path, 'r', encoding='utf-8') as f:
        results = json.load(f)  # 读取现有内容
else:
    results = []

# 遍历每个任务，提取 Final answer 和 Answer
for index in range(start_index, total_tasks):
    task = data[index]
    final_answer = task['Final answer']
    Response = task['Response']
    question = task['Question']
    steps = task['Steps']
    
    # 打印当前进度
    elapsed_time = time.time() - start_time
    estimated_total_time = (elapsed_time / (index + 1)) * total_tasks
    remaining_time = estimated_total_time - elapsed_time

    print(f"Processing Task {index + 1} of {total_tasks}... Estimated remaining time: {remaining_time:.2f} seconds")
    message_content = (
        "You will be provided with: 1. A reference answer that follows standard reasoning steps. 2. A model-generated response containing errors. Your task is to analyze the errors, attribute them to their root causes, and classify them into an appropriate error type and subtype based on the following categories: 1. **Perception & Input Errors** - Perceptual Error: Misinterprets visual or structured input (e.g., tables, charts). - Input Parsing Error: Mishandles input format, structure, or symbols (e.g., JSON, XML). 2. **Knowledge & Comprehension Errors** - Lack of Knowledge: Lacks necessary domain knowledge. - Factual Error: Provides incorrect or hallucinated facts. - Misinterpretation of Question Intent: Misunderstands task requirements. 3. **Logical & Reasoning Errors** - Logical Reasoning Error: Produces inconsistent or invalid reasoning. - Inductive Reasoning Error: Incorrectly generalizes from specific cases. - Deductive Reasoning Error: Misapplies general rules to specific instances. - Long-range Dependency Error: Fails to maintain key context across reasoning steps. - Hypothesis Generation Error: Assumes unsupported premises. - Causal Reasoning Error: Misidentifies cause-effect relationships. - Analytical Reasoning Error: Struggles with multi-step analysis (e.g., mathematical proofs). 4. **Task Execution Errors** - Arithmetic Error: Makes numerical miscalculations. - Constraint Violation Error: Ignores explicit constraints (e.g., word limits, formatting). - Planning & Omission Error: Skips necessary reasoning steps or lacks structural coherence. 5. **Refusal & Inability Errors** - Overly Conservative Refusal: Unjustified refusal despite sufficient information. - Failure to Answer: States inability to respond when reasoning is possible. - Model Breakdown: Produces irrelevant, incoherent, or nonsensical output. 6. **Generation & Output Errors** - Grammar & Syntax Error: Contains grammatical or syntactical mistakes. - Disorganized Response: Presents information in a confusing manner. - Hallucination Error: Generates non-existent or fabricated content. - Redundancy & Repetition Error: Repeats content excessively. - Ambiguous Response: Provides vague or unclear answers. 7. **Other Errors** - Any errors that do not fit into the above categories. **Response Format**: - Analysis: {Detailed analysis of the errors, including their root causes} - Error Type: {Main error category} - Error Subtype: {Specific error subtype}"
        f"Question：{question}\n\n"
        f"Reference answer：{final_answer}\n\n"
        f"Reference Steps：{steps}\n\n"
        f"Response：{Response}\n\n"
    )
    print(message_content)
    
    # 发送请求到模型
    success = 0
    while success == 0:
        try:
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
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
    result_entry["Error Analysis"] = model_response
    results.append(result_entry)
    # 实时保存结果到 JSON 文件
    with open(output_file_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=4)

print("结果已存储")
