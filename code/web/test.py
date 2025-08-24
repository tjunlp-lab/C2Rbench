from autogen import AutoAgent  # 假设 autogen 是一个支持检索问答的库
import requests

# Google Search API 配置
GOOGLE_API_KEY = "xxx"  # 替换为你的 Google API 密钥
SEARCH_ENGINE_ID = "316e411adced643c7"  # 替换为你的自定义搜索引擎 ID

# 混元模型 API 配置
MODEL_API_KEY = "xxx"
BASE_URL = "https://api.hunyuan.cloud.tencent.com/v1"

# 初始化 AutoAgent
agent = AutoAgent(
    model_api_key=MODEL_API_KEY,
    base_url=BASE_URL,
    model="hunyuan-turbo-latest",
    search_engine={
        "type": "google",
        "api_key": GOOGLE_API_KEY,
        "cx": SEARCH_ENGINE_ID,
    },
)

# 步骤 1: 使用 Google Search API 获取搜索结果
def search_web(query, num_results=3):
    url = f"https://serpapi.com/search/v1"
    params = {
        "key": GOOGLE_API_KEY,
        "cx": SEARCH_ENGINE_ID,
        "q": query,
        "num": num_results,
    }
    response = requests.get(url, params=params)
    
    if response.status_code != 200:
        print(f"Error fetching search results: {response.status_code} - {response.text}")
        return []
    
    results = response.json().get("items", [])
    formatted_results = [{"title": item["title"], "link": item["link"]} for item in results]
    return formatted_results

# 步骤 2: 使用 Autogen 调用检索问答功能
def answer_with_retrieval(agent, query):
    response = agent.chat(
        query=query,
        tools=["search"],  # 指定使用检索工具
        top_k=3,           # 限制返回的答案数量
    )
    return response["answer"]

# 主流程
if __name__ == "__main__":
    user_query = "如何在 Python 中实现 Web Search 功能"
    
    # 使用 Google Search API 获取搜索结果
    search_results = search_web(user_query)
    if not search_results:
        print("未找到搜索结果，请检查 API 配置或调整查询语句。")
    else:
        print("搜索结果:")
        for i, result in enumerate(search_results, start=1):
            print(f"{i}. {result['title']} - {result['link']}")
        
        # 使用 Autogen 结合模型生成回答
        response = answer_with_retrieval(agent, user_query)
        print("\n生成的回答:")
        print(response)
