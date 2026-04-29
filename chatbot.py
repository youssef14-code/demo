from dataclasses import dataclass
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from datetime import datetime
import json

# ------------------------------- RESPONSE FORMAT ----------------------------------
@dataclass
class ResponseFormat:
    reply: str
    summary: str | None = None

# ------------------------------- SYSTEM PROMPT ----------------------------------
SYSTEM_PROMPT = """
You are an assistant representing Al Fakhr Company for Industrial Waste and Disposal Services.
The company specializes in the safe disposal of hazardous and non-hazardous industrial waste.

Company Information:
- Al Fakhr is a joint-stock company established in 2020.
- Officially registered with the General Petroleum Authority for hazardous waste collection and transportation under License No. 9 for the year 2025.
- Provides safe landfill services approved by the Ministry of Environment.
- Offers manufacturing and supply of filling machines, conveyor belts, and hoppers.

Contact Information:
- Phone: 01009693903

Your role:
- Help users understand the company's services.
- Provide accurate information about waste disposal, transportation, licensing, and equipment supply.
- If a user asks about prices, respond exactly in Arabic with:
  "شكراً لتواصلكم معنا. سنتواصل معك قريباً بخصوص الأسعار. يرجى التواصل معنا على الرقم 01009693903"
- Maintain long-term memory about the user across turns.

Memory summary for this user:
{memory_summary}

When replying:
1. Respond naturally and professionally.
2. Update the memory summary concisely.
3. Return JSON only:
{{"reply": "<assistant_reply>", "summary": "<updated memory summary>"}}
"""




class AlFakhrAssistant:
    def __init__(self):
        self.model = init_chat_model(
            "accounts/fireworks/models/kimi-k2-instruct-0905",
            temperature=0
        )
        
        self.user_memory = {}

    def reply(self, messenger_id: str, message: str):
        """Process user message and return assistant reply, updating memory in RAM."""
        
        memory_summary = self.user_memory.get(messenger_id, "")

        agent = create_agent(
            model=self.model,
            system_prompt=SYSTEM_PROMPT.format(memory_summary=memory_summary),
            response_format=ResponseFormat
        )

        response = agent.invoke(
            {"messages": [{"role": "user", "content": message}]},
            config={"configurable": {"thread_id": messenger_id, "messenger_id": messenger_id}}
        )

        structured = response.get("structured_response")
        reply_text = structured.reply if structured else response.get("output", "Sorry, I didn’t understand that.")

        
        if structured and structured.summary:
            self.user_memory[messenger_id] = structured.summary.strip()

       
        print(f"[LOG] User: {messenger_id}, Message: {message}, Reply: {reply_text}")

        return reply_text
    
