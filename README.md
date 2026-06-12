# 🦷 Bright Smiles Dental Assistant

An intelligent, production-ready Agentic AI front-desk assistant built for the **Bright Smiles Dental Clinic**. This chatbot handles natural patient conversations, dynamically looks up available calendar slots, validates date inputs, books appointments straight into a local database, and provides certified dental first-aid advice.

---

## ⚙️ Architecture & How It Works

The application avoids the rigid dependencies of legacy orchestration frameworks by implementing a custom, update-proof **Gatekeeper & Guardrail Loop Pattern**. 

### 🏗️ Data & Logic Flow Diagram 

```text
  [ User Input ] (e.g., "Hi, I'm Aditya. Book 11am tomorrow")
         │
         ▼
 ┌────────────────────────────────────────────────────────┐
 │ 1. LLM Evaluation Loop (Llama 3.1 8B Instant)          │
 │    - Evaluates intent against System Prompt            │
 │    - Prepares tool payload if parameters are detected  │
 └───────────────────────┬────────────────────────────────┘
                         │
                         ▼
 ┌────────────────────────────────────────────────────────┐
 │ 2. Advanced Date Validation Guardrail                  │
 │    - Structural Check: Must follow YYYY-MM-DD          │
 │    - Logical Check: Rejects impossible days/months     │
 │    - Past-Date Check: Blocks dates before June 12, 2026│
 └───────────────────────┬────────────────────────────────┘
                         │ (If Date is Valid)
                         ▼
 ┌────────────────────────────────────────────────────────┐
 │ 3. Sequential Gatekeeper Validation                    │
 │    - Analyzes tool arguments for required slots        │
 │    - Validates: [Name] + [Phone] + [Date] + [Time]     │
 └───────────────────────┬────────────────────────────────┘
                         │
            ┌────────────┴────────────┐
            │                         │
    (Missing Pieces)          (All 4 Pieces Ready)
            │                         │
            ▼                         ▼
 ┌────────────────────┐    ┌────────────────────────────────┐
 │ Intercept Loop     │    │ 4. Verified Database Execution │
 │ Prompts user for   │    │    - Invokes SQLite Tool       │
 │ remaining data     │    │    - Confirms slot persistence │
 └────────────────────┘    └────────────────┬───────────────┘
                                            │
                                            ▼
                           ┌────────────────────────────────┐
                           │ 5. Success State Lockdown      │
                           │    - Freezes booking process   │
                           │    - Routes straight to warm   │
                           │      conversational exit text  │
                           └────────────────────────────────┘

Step-by-Step Conversation Blueprint
1.Greeting & Triage: The patient interfaces via Streamlit. If keywords matching pain or dental emergencies are intercepted, the agent pauses routing to look up localized triage procedures immediately.

2.Piecewise Data Collection: When a patient initiates a scheduling flow, the agent queries the database using check_available_slots to return real-time calendar dates.

3.The Gatekeeper Trap: If the patient selects a slot and gives a name, the underlying engine prevents the model from attempting an empty database write. It intercepts the payload, holds the state background memory, and explicitly prompts for the missing phone number.

4.Lockdown Execution: Once all parameters are verified, the local transaction commits. If the user continues talking or typing ("thank you", "okay"), the agent intercepts the session state history, bypasses unnecessary database re-evaluation, and directly presents a friendly confirmation closing.

🚀 Features
Natural Conversational Flows: Seamlessly handles greetings, small talk, and partial/piecewise data collection without crashing or breaking context.

Intelligent Gatekeeper Pattern: Prevents the LLM from executing database bookings prematurely. It ensures the patient's Name, Phone Number, Date, and Time are fully collected before committing changes.

Robust Date Validation Guard: * Rejects bookings or availability lookups for past dates (relative to the system anchor date of June 12, 2026).

Catches completely malformed or impossible calendar inputs (e.g., month 23, day 45).

Emergency Triage & First-Aid: Automatically intercepts distress keywords (e.g., throbbing pain, tooth knocked out, bleeding) to immediately pull live medical triage advice before steering back to scheduling.

Fail-Safe Architecture: Bypasses legacy AgentExecutor package dependencies with a streamlined, update-proof custom execution loop.


🛠️ Tech Stack
Frontend UI: Streamlit

Orchestration Framework: LangChain Core

LLM Engine: llama-3.1-8b-instant via GroqCloud Console

Database: SQLite Engine


dental-chatbot/
│
├── app.py                 # Streamlit UI configuration and state wrapper
├── dental_agent.py        # Core AI Brain, Guardrails, and Gatekeeper loop logic
├── dental_tools.py        # Database connectors and first-aid logic tools
├── dental_db.py           # SQLite database initializing script
├── requirements.txt       # Production library dependencies
├── .env                   # Secret configuration keys (Keep Private!)
└── README.md              # Documentation