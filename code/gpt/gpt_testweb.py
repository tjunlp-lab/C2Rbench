import os
from langchain.agents import load_tools
from langchain.agents import initialize_agent
from langchain.llms import OpenAI
from langchain.agents import AgentType
os.environ["SERPAPI_API_KEY"] = 'xxx'
os.environ["OPENAI_API_KEY"] = 'xxx'
# 加载 OpenAI 模型
llm = OpenAI(temperature=0,max_tokens=2048,model="gpt-4o")
# 加载 serpapi ⼯具
tools = load_tools(["serpapi"])
# ⼯具加载后都需要初始化，verbose 参数为 True，会打印全部的执⾏详情
agent = initialize_agent(tools, llm, agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION, verbose=True)
# 运行 agent
agent.run("2024年6月淘宝销量第三的冰箱的官网定价与拼多多同期销量第三的冰箱官网定价相差多少钱？")