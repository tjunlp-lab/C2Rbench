import google.generativeai as genai
import numpy as np
import chardet
import pandas as pd
import time
from googleapiclient.errors import HttpError
from http.client import RemoteDisconnected

def retry_upload(file_path, retries=3, delay=1):
    for attempt in range(retries):
        try:
            # 上传文件
            sample_pdf = genai.upload_file(file_path)
            print(f"文件 {file_path} 上传成功!")
            return sample_pdf  # 成功后返回上传结果
        except (RemoteDisconnected, HttpError) as e:
            print(f"尝试上传文件失败，第 {attempt + 1} 次: {e}")
            if attempt < retries - 1:
                time.sleep(delay)
                delay *= 2  # 增加延迟时间（指数退避）
            else:
                print("多次重试失败，无法上传文件。")
                raise  # 最后一次失败时重新抛出异常

def test_gemini_file_upload(model, prompt, file_path1, file_path2):
    timeout=30
    
    # 上传文件
    sample_pdf1 = retry_upload(file_path1)
    print("sample_pdf1:", sample_pdf1)
    
    sample_pdf2 = retry_upload(file_path2)
    print("sample_pdf2:", sample_pdf2)

    # 执行多模态内容生成
    response = model.generate_content([prompt, sample_pdf1, sample_pdf2], stream=False)


if __name__ == '__main__':
    prompt="给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{你的分析}\n\n答案：{你的答案}的格式来回复。佛山照明计划在2021年通过二级市场购买国星光电部分股份的最大金额是多少？"
    file_path1='data/files/06033a.pdf'
    file_path2='data/files/06033b.pdf'
    apikey = "xxx"

    genai.configure(api_key=apikey)
    model_name = "gemini-1.5-flash"
    generation_config = {
        "temperature": 0.0,
    }
    safety_settings = [
        {
            "category": "HARM_CATEGORY_HARASSMENT",
            "threshold": "BLOCK_NONE"
        },
        {
            "category": "HARM_CATEGORY_HATE_SPEECH",
            "threshold": "BLOCK_NONE"
        },
        {
            "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
            "threshold": "BLOCK_NONE"
        },
        {
            "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
            "threshold": "BLOCK_NONE"
        },
    ]
    model = genai.GenerativeModel(model_name=model_name, 
                                 generation_config=generation_config,
                                 safety_settings=safety_settings)
    test_gemini_file_upload(model,prompt,file_path1,file_path2)


    test_gemini_file_upload(apikey, prompt="给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{你的分析}\n\n答案：{你的答案}的格式来回复。如果该商铺之前没有其他库存，且预计七月份销量与6月持平，那么该商铺还需要进多少货？", file_path1='data/files/06134a.csv')

