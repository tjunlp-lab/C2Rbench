import google.generativeai as genai
import PIL.Image
import numpy as np
import chardet
import pandas as pd

def gemini_pro_vision(model, prompt, image_path):
    img = PIL.Image.open(image_path)
    # Pass the text and the string version of the CSV to the model
    response = model.generate_content([prompt, img], stream=True)
    response.resolve()
    # Print the model's response
    print(response.text)

if __name__ == '__main__':
    prompt="给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{你的分析}\n\n答案：{你的答案}的格式来回复。从所给的四个选项中，选择最合适的一个填入问号处，使之呈现一定规律性"
    file_path='data/files/01001.png'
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
    gemini_pro_vision(model,prompt,file_path)