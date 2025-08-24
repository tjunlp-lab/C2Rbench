from zhipuai import ZhipuAI
import base64

client = ZhipuAI(api_key="xxx") # 填写您自己的APIKey
img_path = "data/files/01001.png"
prompt = "给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{你的分析}\n\n答案：{你的答案}的格式来回复。\n\n"
question = '从所给的四个选项中，选择最合适的一个填入问号处，使之呈现一定规律性。'
task_input = f"{prompt}问题：{question}\n"
with open(img_path, 'rb') as img_file:
    img_base = base64.b64encode(img_file.read()).decode('utf-8')

response = client.chat.completions.create(
    model="glm-4v-plus",  # 填写需要调用的模型名称
    messages=[
      {
        "role": "user",
        "content": [
          {
            "type": "image_url",
            "image_url": {
                "url": img_base
            }
          },
          {
            "type": "text",
            "text": task_input
          }
        ],
      }
    ],
    temperature=0.0,
    do_sample = False
)
print(response.choices[0].message.content)