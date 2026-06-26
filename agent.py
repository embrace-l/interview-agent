from openai import OpenAI
import os
import json
from dotenv import load_dotenv
load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

session_data={
    "resume_text":"",
    "questions":[],
    "current_index":0,
    "history":[]
}

def generate_interview_questions(resume_txt:str)->list[str]:
    system_prompt = (
        "你是一个经验丰富的技术面试官。"
        "我会给你一份候选人的简历，请你仔细阅读后，"
        "严格基于简历中提到的具体技术和项目经验来提问，"
        
        "生成3个有针对性的技术面试问题。"
        "问题应该考察候选人对所用技术的理解深度，以及在实际项目中的思考。"
         "必须遵守以下规则："
        "1. 问题中涉及的技术，必须是简历里明确提到的。简历没提的技术，绝对不要问。"
        "2. 问题要结合简历里的具体项目来问，体现出对这个项目的深入了解。"
        "3. 每个问题应该考察候选人对所用技术的理解深度，以及在实际项目中遇到的挑战。"
        ""
        "请用严格的JSON格式输出，不要带任何额外文字。"
        '格式：{"questions": ["问题1", "问题2", "问题3"]}'
    )

    messages=[
        {"role":"system","content":system_prompt},
        {"role":"user","content":f"这是我的简历：\n{resume_txt}"}
    ]

    response=client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        temperature=0.7
    )

    result_str=response.choices[0].message.content
    if "```" in result_str:
        result_str=result_str.split("```")[1].replace("json","").strip()
    
    result=json.loads(result_str)
    return result["questions"]


def get_feedback_and_next_question(user_answer:str,current_index:int)->tuple[str,str]:
    system_propmt = (
        "你正在进行一场技术面试。"
        "你已经阅读了候选人的简历，并正在逐一提问。"
        "对于候选人的每个回答，你需要："
        "1. 给出简短的点评（2-3句话），指出回答中的亮点或可以改进的地方。"
        "2. 给出下一个面试问题。"
        
        ""
        f"简历内容：\n{session_data['resume_text']}\n"
        f"当前的面试问题列表（共{len(session_data['questions'])}个问题）：\n"
    )

    for i,q in enumerate(session_data['questions']):
        system_propmt+=f"第{i+1}个问题：{q}\n"

    system_propmt+=("\n你已经问过的问题和候选人的回答:\n")

    for item in session_data['history']:
        system_propmt+=f"面试官问：{item['question']}\n"
        system_propmt+=f"候选人答：{item['answer']}\n"
    system_propmt+=(
        f"现在，候选人刚刚回答了第{current_index}个问题。"
        "请先点评这个回答，然后给出下一个问题。"
        "请用JSON格式输出"
         '格式：{"feedback": "点评内容", "next_question": "下一个问题"}'
    )
    messages=[
        {"role":"system","content":system_propmt},
        {"role":"user","content":f"我的回答是{user_answer}"}
    ]

    response=client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        temperature=0.7
    )

    result_str=response.choices[0].message.content
    if "```" in result_str:
        result_str=result_str.split("```")[1].replace("json","").strip()
    
    result=json.loads(result_str)
    return result["feedback"],result["next_question"]

def get_final_evaluation()->tuple[str,int]:
    system_prompt = (
        "你正在进行一场技术面试。面试已经完成。"
        f"简历内容：\n{session_data['resume_text']}\n"
        f"以下是所有的问题和候选人的回答：\n"
    )

    for item in session_data["history"]:
        system_prompt+=f"面试官问：{item['question']}\n"
        system_prompt+=f"候选人答：{item['answer']}\n"

    system_prompt+=(
        "请根据候选人的所有回答，给出一个整体评价（100字左右）"
        "包括技术能力的有点、可以提升的方向，以及一个总体的面试评分（满分100分）"
        "请用json格式输出"
        '格式：{"feedback":"评价的内容"，"score":8}'
    )
    messages=[
        {"role":"system","content":system_prompt},
        {"role":"user","content":"请给出你的评价"}
    ]

    response=client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        temperature=0.7
    )

    result_str=response.choices[0].message.content
    if "```" in result_str:
        result_str=result_str.split("```")[1].replace("json","").strip()

    result=json.loads(result_str)
    return result["feedback"],result.get("score",0)
