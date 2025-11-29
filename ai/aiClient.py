import os

from openai import OpenAI
import dotenv
import SystemAI.systemPrompt as systemPrompt

dotenv.load_dotenv()

client = OpenAI(api_key=os.environ.get("DEEPSEEK_API_KEY"), base_url=os.environ.get("DEEPSEEK_API_BASE"))


def aiClientFunc(messages, name, city, country, DOB, TOB):
    if int(len(messages)) == 0:
        return {"error":True,"response":"No messages received"}
    else:
        systemMessage = systemPrompt.prepareSystemPrompt(name, city, country, DOB, TOB)
        if systemMessage.get("error"):
            return {"error": True, "response": systemMessage.get("message")}
        else:
            finalSystemMessage = {
                "role": "system",
                "content": systemMessage.get("data"),
            }
            messages.insert(0, finalSystemMessage)
            response = ai(messages)
            if response.get("error"):
                return {"error": True, "response": response.get("response")}
            else:
                return {"error": False, "response": response.get("response")}


def ai(finalMessages):
    try:
        response = client.chat.completions.create(
            model="deepseek-reasoner",
            messages=finalMessages,
            stream=False
        )
        return {"error":False,"response":response.choices[0].message.content}

    except Exception as e:
        return {"error":True,"response":e.message}









