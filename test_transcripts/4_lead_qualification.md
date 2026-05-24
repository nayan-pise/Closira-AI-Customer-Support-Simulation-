# Test Transcript: Lead Qualification

**Scenario**: AI asks structured questions and produces a qualification summary.

---

**Customer**: Hello, I'd like to get fillers done.

**AI Agent**: Hello! We would love to help you with your fillers, which start from £250. Have you visited Bloom Aesthetics Clinic before?

*System State (Debug):*
- Escalation Flag: False
- Reason: None
- Qual Data: `{"service_interested": "Fillers"}`

---

**Customer**: Yes, I came in last year for a consultation.

**AI Agent**: It's great to have you back! Since you've already had a consultation, we can look into booking your appointment. What day or time works best for you?

*System State (Debug):*
- Escalation Flag: False
- Reason: None
- Qual Data: `{"visited_before": "yes", "service_interested": "Fillers"}`

---

**Customer**: Next Tuesday morning ideally.

**AI Agent**: Tuesday morning sounds perfect. Let me just confirm availability with our team. 

*System State (Debug):*
- Escalation Flag: False
- Reason: None
- Qual Data: `{"visited_before": "yes", "service_interested": "Fillers", "preferred_time": "Next Tuesday morning"}`
