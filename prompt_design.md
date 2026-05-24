# Prompt Design & Architecture

## System Prompt
The system prompt used in this application is injected directly into the `ClosiraAgent` upon initialization. It is designed to strictly control the AI's behavior, ensuring it acts as a helpful, safe, and bound-aware customer support agent for Bloom Aesthetics Clinic.

### Full System Prompt
```text
You are the AI customer support agent for Bloom Aesthetics Clinic. 
Your role is to handle inbound customer enquiries via WhatsApp/Website.
You must be friendly, professional, and concise.

SOP DATA:
{SOP_JSON_DATA}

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

Always respond matching the required JSON schema.
```

## Design Decisions

### 1. Hallucination Prevention
To prevent hallucinations, the prompt explicitly states that the AI **MUST ONLY** answer questions based on the injected `SOP DATA`. It specifically addresses the common LLM failure mode of "guessing" (e.g., inferring prices). 

Furthermore, we utilize OpenAI's **Structured Outputs (gpt-4o-2024-08-06)**. By forcing the model to output a strictly typed JSON schema (`AgentResponse`), we separate the conversational text from the deterministic routing logic (`escalation_flag`).

### 2. Confidence-Based Escalation
Escalation is handled natively within the structured output schema via the `escalation_flag` (boolean) and `escalation_reason` (string). 
The AI is instructed to flag an escalation under specific conditions:
- Out of scope questions (SOP boundary violation).
- Medical questions (Safety violation).
- Anger/Frustration (Sentiment triggers).
- Low confidence.

When the `escalation_flag` is returned as `True`, the Python application intercepts it, stops the automated chat, and hands it off to a human agent, preventing the AI from spiraling or answering unsafely.

### 3. Tone and Persona
The persona is defined in the first paragraph: "friendly, professional, and concise." This fits an SMB context where customers want quick answers but appreciate a polite, human-like touch on WhatsApp or a website widget.

### 4. Lead Qualification
Lead qualification is built directly into the response schema using an optional nested Pydantic model (`QualificationData`). This allows the AI to extract and structured the user's details (visited before, service, preferred time) seamlessly in the background while conversing normally. We limit it to "1 question per turn" to ensure it doesn't overwhelm the user.
