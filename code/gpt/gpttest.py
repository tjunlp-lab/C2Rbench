import openai
import base64
from openai import OpenAI
#openai.api_key = "sk-Ttwi50Cld6B4BGUT1f07C1E37b684bAaB1A0C32aDe8a7a3f"
#openai.api_base="http://47.236.144.103/v1"
client = OpenAI(
    base_url="https://api.feidaapi.com/v1",
    api_key="xxx"
)

# Function to encode the image
def encode_image(image_path):
  with open(image_path, "rb") as image_file:
    return base64.b64encode(image_file.read()).decode('utf-8')

question = "您好"
#prompt = "给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{你的分析}\n\n答案：{你的答案}的格式来回复。\n\n"
#task_input = f"{prompt}问题：{question}\n"
completion = client.chat.completions.create(
  model="gemini-1.5-pro",
  messages=[
    {"role": "user", 
    "content": [{
          "type": "text",
          "text": question
        }
        ]
    }
  ],
  temperature = 0
)
# Extract the response content
response_content = completion.choices[0].message.content
# Print the decoded response content
print(completion)