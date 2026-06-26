from fastapi import FastAPI,UploadFile,File
from agent import session_data,generate_interview_questions,get_final_evaluation,get_feedback_and_next_question
from models import questionResponse,AnswerRequestion,AnswerResponse

app=FastAPI()


@app.post("/start-interview",response_model=questionResponse)
async def upload_resume(file:UploadFile=File(...)):

    content=await file.read()
    resume_txt=content.decode("utf-8")

    print(f"这份简历内容为：\n{resume_txt}")

    session_data["resume_text"]=resume_txt
    session_data["questions"]=generate_interview_questions(resume_txt)
    session_data['current_index']=1
    session_data["history"]=[]
    
    first_question=session_data['questions'][0]
    return questionResponse(
        question=first_question,
        message="面试开始，请回答第一个问题，回答后，使用/ansewr接口提交你的答案"
    )

@app.post("/answer",response_model=AnswerResponse)
async def submit_answer(request:AnswerRequestion):
    user_answer=request.answer
    current_index=session_data['current_index']

    session_data["history"].append({
        "question":session_data["questions"][current_index-1],
        "answer":user_answer
    })


    if current_index>=len(session_data['questions']):
        feedback,score=get_final_evaluation()
        session_data['current_index']+=1
        return AnswerResponse(
            feedback=feedback,
            next_question="面试结束",
            score=score
        )
    

    else:
        feedback,next_question=get_feedback_and_next_question(user_answer,current_index)
        session_data['current_index']+=1
        return AnswerResponse(
            feedback=feedback,
            next_question=next_question,
            score=None
        )

   