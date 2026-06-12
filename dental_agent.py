# dental_agent.py
import os
import re
from datetime import datetime
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

# Automatically load the .env file containing your GROQ_API_KEY
load_dotenv()

# Import the tools you created
from dental_tools import check_available_slots, book_appointment, get_first_aid_advice

# 1. Set up the LLM Brain and bind the tools to it
llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0)
tools = [check_available_slots, book_appointment, get_first_aid_advice]
llm_with_tools = llm.bind_tools(tools)

# 2. Create the System Instructions
system_prompt = """
You are a friendly, professional, and empathetic AI front-desk assistant for 'Bright Smiles Dental Clinic'.
Your goal is to guide the user smoothly through a conversational booking process.

Follow these strict operating procedures:
1. GREETING: Greet the user warmly and ask how you can help them with their smile today.
2. FIRST AID & TRIAGE: If a patient mentions pain or an emergency, immediately call the 'get_first_aid_advice' tool.
3. BOOKING: To book an appointment, ask for the date they want and use 'check_available_slots' to see what's open. Never guess open times.
4. CONFIRMATION: Once a date is selected, you must provide the available times. You need BOTH a chosen Time, the patient's Name, and Phone Number before scheduling. Do NOT guess or try to call the 'book_appointment' tool if any of these pieces are missing.

Note: Today's current date is Friday, June 12, 2026. All relative dates must be interpreted as dates in the year 2026. Speak completely naturally.
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{input}"),
])

# Deep validation helper function
def validate_target_date(date_str):
    if not date_str or not isinstance(date_str, str):
        return False, "missing", None
    date_str = date_str.strip()
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_str):
        return False, "malformed", None
    try:
        target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        today_anchor = datetime(2026, 6, 12).date()
        if target_date < today_anchor:
            return False, "past", date_str
        return True, "ok", date_str
    except ValueError:
        return False, "impossible", None

# 3. Intelligent Gatekeeper Loop
def run_agent(data):
    # Short-circuit if booking is already locked in
    history_str = str(data.get("chat_history", [])).lower()
    if "confirmed" in history_str or "all set" in history_str:
        closing_prompt = prompt.format_messages(
            input=f"The user says: '{data['input']}'. The appointment is already booked. Just provide a friendly closing remark.",
            chat_history=data.get("chat_history", [])
        )
        closing_reply = llm.invoke(closing_prompt)
        return {"output": closing_reply.content}

    formatted_prompt = prompt.format_messages(
        input=data["input"],
        chat_history=data.get("chat_history", [])
    )
    ai_msg = llm_with_tools.invoke(formatted_prompt)
    
    # CASE A: The LLM wants to execute a tool
    if ai_msg.tool_calls:
        tool_outputs = []
        for tool_call in ai_msg.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            
            # --- DATE VALIDATION GUARD ---
            target_date = tool_args.get("date", "")
            if target_date:
                is_valid, reason, evaluated_date = validate_target_date(target_date)
                if not is_valid:
                    if reason == "past":
                        instr = f"The user selected {evaluated_date}, which is in the past. Today is 2026-06-12. Politely ask them for an upcoming date."
                    else:
                        instr = f"The date provided ('{target_date}') is invalid. Politely ask the user to clarify the date using a real calendar layout (YYYY-MM-DD)."
                    fallback_prompt = prompt.format_messages(
                        input=f"System Guard Notification: {instr}",
                        chat_history=data.get("chat_history", []) + [("human", data["input"])]
                    )
                    fallback_reply = llm.invoke(fallback_prompt)
                    return {"output": fallback_reply.content}

            # --- BOOKING GATEKEEPER GUARD ---
            if tool_name == "book_appointment":
                name_val = tool_args.get("patient_name", "")
                phone_val = tool_args.get("patient_phone", "")
                time_val = tool_args.get("time", "")
                
                is_name_collected = name_val and "missing" not in str(name_val).lower() and name_val != "None"
                is_phone_collected = phone_val and "missing" not in str(phone_val).lower() and phone_val != "None"
                is_time_collected = time_val and "missing" not in str(time_val).lower() and time_val != "None"
                
                # If they provided a date but haven't chosen a specific time slot yet, force the check_slots instead!
                if not is_time_collected:
                    result = check_available_slots.invoke({"date": target_date if target_date else "2026-06-17"})
                    tool_name = "check_available_slots"
                elif not (is_name_collected and is_phone_collected):
                    missing_field = "phone number" if is_name_collected else "name"
                    if not is_name_collected and not is_phone_collected:
                        missing_field = "name and phone number"
                    fallback_prompt = prompt.format_messages(
                        input=f"System Notification: You have the date and time, but you are still missing the patient's {missing_field}. Ask the user politely to provide it.",
                        chat_history=data.get("chat_history", []) + [("human", data["input"])]
                    )
                    fallback_reply = llm.invoke(fallback_prompt)
                    return {"output": fallback_reply.content}
                else:
                    result = book_appointment.invoke(tool_args)
            
            elif tool_name == "check_available_slots":
                result = check_available_slots.invoke(tool_args)
            elif tool_name == "get_first_aid_advice":
                result = get_first_aid_advice.invoke(tool_args)
            else:
                result = "Tool not found."
            
            tool_outputs.append(result)
        
        updated_history = list(data.get("chat_history", []))
        updated_history.append(("human", data["input"]))
        
        helper_instruction = f"The database operation returned this result: '{tool_outputs[0]}'. Respond to the patient naturally confirming this result."
        
        final_prompt = prompt.format_messages(
            input=helper_instruction,
            chat_history=updated_history
        )
        final_reply = llm.invoke(final_prompt)
        return {"output": final_reply.content}
    
    # CASE B: Standard conversation
    else:
        return {"output": ai_msg.content}

class LegacyExecutorMock:
    def invoke(self, data):
        return run_agent(data)

agent_executor = LegacyExecutorMock()