# ProductOS AI 🚀
### AI-Powered Product Decision Intelligence Platform

ProductOS AI is an AI-powered Product Decision Intelligence Platform designed to help product teams turn customer feedback into actionable product decisions.

It connects customer intelligence, problem discovery, feature prioritisation, experimentation and AI-assisted decision-making in one platform.

The goal is to help product teams make more structured, evidence-based product decisions throughout the product lifecycle.

---

## ✨ Key Features

### 1. Customer Intelligence
- Upload customer feedback using CSV files.
- Analyse customer sentiment and feedback categories.
- Search and filter customer feedback.
- Export feedback records to CSV.
- View customer feedback summaries.

### 2. Problem Discovery
- Identify potential product problems from negative feedback.
- Group feedback into meaningful categories.
- View supporting customer feedback.
- Track problem validation status.

### 3. Feature Prioritisation
- Prioritise product features using the RICE framework.
- Calculate RICE scores automatically.
- Rank features based on their prioritisation scores.

**RICE Formula:**

RICE Score = (Reach × Impact × Confidence) / Effort

### 4. Experiment Lab
- Create product experiments.
- Define hypotheses and success metrics.
- Set baseline and target values.
- Track experiment status.
- Record actual results.

### 5. AI Product Copilot
- Generate product insights from customer feedback.
- Ask product management questions.
- Receive AI-generated recommendations.
- Maintain chat history using SQLite.
- Run local AI inference using Ollama.

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | Vue 3, JavaScript, Bootstrap 5 |
| Backend | Python, Flask, REST APIs |
| Database | SQLite, Flask-SQLAlchemy |
| Data Processing | Pandas, NumPy |
| AI Integration | Ollama, Llama 3.2 3B |
| HTTP Client | Axios |
| Development Tools | VS Code, Git, GitHub |

---

## 🏗️ Project Architecture

```text
ProductOS-AI/
│
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── models.py
│   ├── requirements.txt
│   │
│   └── services/
│       ├── ai_service.py
│       ├── analytics_service.py
│       ├── feedback_service.py
│       ├── prioritization_service.py
│       └── problem_service.py
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── views/
│   │   ├── services/
│   │   ├── App.vue
│   │   └── main.js
│   └── package.json
│
├── sample_data/
│   ├── edtech_feedback.csv
│   ├── fintech_feedback.csv
│   └── hrtech_feedback.csv
│
├── requirements.txt
└── .gitignore
```

---

## ⚙️ Installation and Setup

### Prerequisites

Install the following:

- Python 3.10 or later
- Node.js and npm
- Git
- Ollama

### 1. Clone the repository

```bash
git clone https://github.com/harshsinghh754/ProductOS-AI.git

cd ProductOS-AI
```

### 2. Set up the backend

```bash
cd backend

python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Configure your environment variables in `backend/.env`:

```env
SECRET_KEY=your-secret-key
```

Start the Flask backend:

```bash
python app.py
```

The backend runs at:

`http://127.0.0.1:5000`

### 3. Set up the frontend

Open another terminal:

```bash
cd frontend

npm install

npm run dev
```

The Vue application runs at:

`http://localhost:5173`

### 4. Set up local AI using Ollama

Install Ollama and download the model:

```bash
ollama pull llama3.2:3b
```

Make sure the Ollama service is running before using AI Copilot.

---

## 📊 Sample Datasets

The repository includes sample feedback datasets for three industries:

- EdTech
- FinTech
- HRTech

These datasets can be used to explore customer feedback analysis and demonstrate the platform's capabilities.

---

## 🎯 Product Vision

ProductOS AI aims to support the complete product decision lifecycle:

**Customer Signals → Problem Discovery → Product Decisions → Experiments → Measured Outcomes**

The long-term vision is to support multiple products and industries through independent workspaces and intelligent product analytics.

---

## 🔮 Future Enhancements

- Multi-workspace management and switching.
- Automated integrations with CRM and customer feedback platforms.
- n8n workflow automation.
- Advanced product analytics and visualisations.
- Improved AI-powered product recommendations.
- Deployment and cloud infrastructure.

---

## 👨‍💻 Author

**Harsh Singh**

GitHub: https://github.com/harshsinghh754

Project: https://github.com/harshsinghh754/ProductOS-AI

---

*ProductOS AI is an evolving portfolio project exploring the intersection of Product Management, Artificial Intelligence and Data Analytics.*
