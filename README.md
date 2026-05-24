# Closira AI Support Agent

A Python-based AI workflow simulating a customer support agent for Bloom Aesthetics Clinic. This project demonstrates FAQ answering, lead qualification, escalation detection, and conversation summarization using the OpenAI API.

## Requirements
- Python 3.10+
- OpenAI API Key

## Setup Instructions

1. Clone or download the repository.
2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Create a `.env` file in the root directory and add your OpenAI API key:
   ```env
   OPENAI_API_KEY=your_api_key_here
   ```

## How to Run
Run the interactive CLI simulation:
```bash
python main.py
```

- Type your messages as a customer.
- To end the conversation and see the final summary, type `exit` or `quit`.
- Watch the `System State (Debug)` panel to see how the AI extracts lead qualification data and triggers escalations in real-time.

## Expected Behaviors (Test Transcripts)
You can find simulated transcripts of the 5 expected behaviors in the `test_transcripts/` directory:
1. `1_in_sop.md`: Answering accurately from the SOP.
2. `2_out_of_scope.md`: Acknowledging gaps and escalating.
3. `3_escalation.md`: Detecting frustration/complaints.
4. `4_lead_qualification.md`: Structured data collection.
5. `5_conversation_summary.md`: End-of-session summary.

## Known Limitations / Trade-offs
- **Single Turn Processing:** The summary generation at the end passes the entire chat history. For very long conversations, this might hit context limits (though highly unlikely in a short support chat).
- **Hardcoded SOP:** The SOP is loaded from a static `sop.json`. In a real production environment, this would likely be connected to a RAG pipeline or a dynamic knowledge base.
