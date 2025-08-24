import google.generativeai as genai
import PIL.Image
import numpy as np
import chardet
import pandas as pd

def test_gemini_pro_vision(apikey, text, image_path):
    # Configure API key and model
    genai.configure(api_key=apikey, transport='rest')
    model = genai.GenerativeModel('gemini-1.5-pro')

    # Read the file and detect encoding
    with open(image_path, 'rb') as f:
        result = chardet.detect(f.read())  # Detect encoding
        encoding = result['encoding']

    # Read CSV into DataFrame
    df = pd.read_csv(image_path, encoding=encoding)
    print("DataFrame content:")
    print(df)

    # Convert DataFrame to string
    df_string = df.to_string(index=False)  # Convert without including the index
    print(df_string)

    # Pass the text and the string version of the CSV to the model
    response = model.generate_content([text, df_string], stream=True)
    response.resolve()
    
    # Print the model's response
    print(response.text)

if __name__ == '__main__':
    apikey = ""
    test_gemini_pro_vision(apikey, text="给你一个问题，请你首先给出思考过程，最后给出一个简短的结论（或者选项、答案）。请按照分析：{你的分析}\n\n答案：{你的答案}的格式来回复。如果该商铺之前没有其他库存，且预计七月份销量与6月持平，那么该商铺还需要进多少货？", image_path='data/files/06134a.csv')
