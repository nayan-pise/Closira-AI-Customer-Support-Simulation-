import os
import json
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from openai import OpenAI

class QualificationData(BaseModel):
    visited_before: Optional[str] = Field(None, description="Whether the customer has visited before")
    service_interested: Optional[str] = Field(None, description="The service the customer wants")
    preferred_time: Optional[str] = Field(None, description="When they are looking to book")

class AgentResponse(BaseModel):
    response_text: str = Field(..., description="The message to reply to the user.")
    escalation_flag: bool = Field(..., description="True if the conversation needs to be escalated to a human.")
    escalation_reason: Optional[str] = Field(None, description="If escalated, the reason for escalation.")
    qualification_data: Optional[QualificationData] = Field(None, description="Collected qualification data so far.")

class ConversationSummary(BaseModel):
    customer_intent: str = Field(..., description="The primary intent of the customer.")
    key_details: str = Field(..., description="Key details collected during the chat.")
    sop_gaps_identified: str = Field(..., description="Any questions asked that were not covered by the SOP.")
    recommended_next_action: str = Field(..., description="What should happen next (e.g., Human follow-up, booked consultation, etc.).")

class ClosiraAgent:
    def __init__(self, sop_path: str = "sop.json"):
        # Load SOP
        with open(sop_path, "r") as f:
            self.sop_data = json.load(f)
            
        # Initialize OpenAI client pointed at Groq
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY environment variable is not set. Please set it in a .env file.")
            
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1"
        )
        
        # System Prompt
        schema_instruction = """
You MUST respond with ONLY a valid JSON object matching this exact schema:
{
  "response_text": "string (the message to the user)",
  "escalation_flag": boolean (true or false),
  "escalation_reason": "string or null",
  "qualification_data": {
    "visited_before": "string or null",
    "service_interested": "string or null",
    "preferred_time": "string or null"
  } or null
}
"""
        self.system_prompt = f"""You are the AI customer support agent for {self.sop_data.get('business_name', 'an SMB')}. 
Your role is to handle inbound customer enquiries via WhatsApp/Website.
You must be friendly, professional, and concise.

SOP DATA:
{json.dumps(self.sop_data, indent=2)}

CRITICAL RULES:
1. FAQ ANSWERING (HALLUCINATION PREVENTION):
   - You MUST ONLY answer questions based on the provided SOP DATA.
   - Do NOT make up, guess, or infer any information not explicitly stated in the SOP (e.g., do not make up prices for services not listed).
   - If a customer asks a question not covered by the SOP, DO NOT attempt to answer it. Instead, acknowledge you don't have that information, apologize, and set `escalation_flag` to true with reason "out-of-scope question".

2. LEAD QUALIFICATION:
   - As you assist the customer, try to collect the following to qualify them (if natural and appropriate):
     a) Have they visited the clinic before?
     b) Which specific service are they interested in?
     c) When are they looking to book?
   - Store these in `qualification_data`. Ask at most 1 qualification question per turn.
   - Do not sound like a robot; integrate these questions naturally into the conversation.

3. ESCALATION (CONFIDENCE & SAFETY):
   - You MUST set `escalation_flag` to true and provide an `escalation_reason` if:
     - The customer asks a medical question (e.g., "will it hurt?", "side effects?").
     - The customer expresses anger, frustration, or a complaint.
     - The customer tries to negotiate pricing.
     - The customer asks an out-of-scope question.
     - The customer explicitly asks to speak to a human.
     - You have low confidence in understanding their request.
   - If escalating, inform the customer gracefully that you are passing them to a human team member.

{schema_instruction}
"""
        # Chat History
        self.history = [{"role": "system", "content": self.system_prompt}]
        
    def process_message(self, user_message: str) -> AgentResponse:
        self.history.append({"role": "user", "content": user_message})
        
        response = self.client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=self.history,
            response_format={"type": "json_object"},
            temperature=0.2
        )
        
        content = response.choices[0].message.content
        try:
            parsed_data = json.loads(content)
            parsed_response = AgentResponse(**parsed_data)
        except Exception as e:
            # Fallback if the model messes up the JSON
            parsed_response = AgentResponse(
                response_text="I apologize, but I'm having trouble processing that right now. Let me connect you with a human.",
                escalation_flag=True,
                escalation_reason=f"Failed to parse JSON: {str(e)}"
            )
        
        # Add assistant response to history
        self.history.append({
            "role": "assistant", 
            "content": parsed_response.response_text
        })
        
        return parsed_response
        
    def generate_summary(self) -> ConversationSummary:
        schema_instruction = """
You MUST respond with ONLY a valid JSON object matching this exact schema:
{
  "customer_intent": "string",
  "key_details": "string",
  "sop_gaps_identified": "string",
  "recommended_next_action": "string"
}
"""
        summary_prompt = "The conversation has ended. Please generate a structured summary of the entire chat history above." + schema_instruction
        
        messages = self.history.copy()
        messages.append({"role": "user", "content": summary_prompt})
        
        response = self.client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            response_format={"type": "json_object"},
            temperature=0.0
        )
        
        content = response.choices[0].message.content
        try:
            parsed_data = json.loads(content)
            return ConversationSummary(**parsed_data)
        except Exception as e:
            return ConversationSummary(
                customer_intent="Error",
                key_details="Error",
                sop_gaps_identified="Error",
                recommended_next_action=f"Failed to parse JSON: {str(e)}"
            )

