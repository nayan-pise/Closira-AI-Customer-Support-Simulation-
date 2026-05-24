# Test Transcript: Conversation Summary

**Scenario**: At session end, AI produces a clean, structured summary with intent, details, and next action.

---

**Customer**: Hi, what time do you open?

**AI Agent**: Hello! We are open Monday through Saturday, from 9 am to 7 pm. Is there anything specific you are looking to book today?

*System State (Debug):*
- Escalation Flag: False
- Reason: None
- Qual Data: `{}`

---

**Customer**: I want to book Botox for tomorrow at 10 am.

**AI Agent**: Great, we can certainly help with Botox! Treatments start from £200. Just to check, have you visited our clinic before?

*System State (Debug):*
- Escalation Flag: False
- Reason: None
- Qual Data: `{"service_interested": "Botox", "preferred_time": "Tomorrow at 10 am"}`

---

**Customer**: No, first time. Actually I have to go, bye.
**Customer**: exit

**Generating Conversation Summary...**
*Summarizing...*

**Conversation Summary**
**Intent**: Customer wants to book a Botox appointment.
**Details**: Customer is a first-time visitor looking for a Botox appointment tomorrow at 10 am.
**SOP Gaps**: None identified.
**Next Action**: Human agent to follow up on WhatsApp to confirm the 10 am appointment for tomorrow and take the deposit (if required) since they dropped off.
