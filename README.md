✨ Anvi AI — Your Personal AI Assistant

<p align="center">
<strong>An intelligent, interactive AI chatbot powered by FastAPI, LangChain, and Groq.</strong>
</p>

<p align="center">
<img src="https://img.shields.io/badge/Python-3.14+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
<img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"/>
<img src="https://img.shields.io/badge/LangChain-LLM%20Integration-1C3C3C?style=for-the-badge" alt="LangChain"/>
<img src="https://img.shields.io/badge/Groq-AI%20Inference-F55036?style=for-the-badge" alt="Groq"/>
<img src="https://img.shields.io/badge/JavaScript-Frontend-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black" alt="JavaScript"/>
</p>

<p align="center">
<a href="https://github.com/varnikaaa119-bit/Chatbot">Repository</a> •
<a href="#-features">Features</a> •
<a href="#-installation-and-setup">Installation</a> •
<a href="#-api-documentation">API Documentation</a>
</p>

📌 About the Project

Anvi AI is a full-stack, web-based conversational assistant designed to make everyday interactions with artificial intelligence simple, intuitive, and engaging.

Built using Python, FastAPI, LangChain, and Groq, the application combines a Python-powered backend with a modern, responsive frontend to deliver AI-generated responses through an interactive chat interface.

Powered by Groq's LLM inference and LangChain, Anvi maintains conversation context within individual browser sessions, enabling more natural and meaningful interactions.

The project demonstrates practical implementation of:

Large Language Model (LLM) integration
Prompt engineering and context-aware responses
RESTful API development using FastAPI
Session-based conversation management
Frontend and backend integration
Responsive UI development
Environment-based configuration and API security
🌟 Features
Feature	Description
🤖 AI-Powered Conversations	Generate intelligent responses using Groq's LLM API and LangChain.
✨ Personalized AI Assistant	Anvi follows a predefined system prompt to maintain a friendly, professional personality.
🧠 Session-Based Memory	Maintain separate conversation histories using unique browser session IDs.
💬 Context-Aware Responses	Retain recent conversation messages to support contextual follow-up questions.
🎨 Modern Chat Interface	Clean interface with a sidebar, welcome screen, chat area, and interactive message composer.
🌗 Light & Dark Themes	Switch between themes with user preference persistence using local storage.
💡 Suggested Prompts	Start conversations using predefined interactive prompts.
⌨️ Typing Indicator	Display an animated indicator while the AI generates a response.
📱 Responsive Design	Adapt the interface to desktop, tablet, and mobile screen sizes.
📝 Dynamic Input Handling	Character counter, auto-resizing textarea, and Enter-to-send functionality.
🔄 Conversation Management	Start new conversations and clear the current session's chat history.
❤️ API Health Monitoring	Dedicated health-check endpoint to verify backend availability.
🔐 Secure Configuration	Load API credentials through environment variables.
🖥️ Application Screenshots

## 🖥️ Application Screenshots

The following screenshots showcase the Anvi AI interface, personalized welcome experience, and interactive assistant capabilities.

<p align="center">
  <img src="docs/images/welcome-screen.png" alt="Anvi AI Welcome Screen" width="85%"/>
  <br/>
  <em>Welcome Screen — Personalized greeting with interactive feature suggestions</em>
</p>

<p align="center">
  <img src="docs/images/plan-my-day.png" alt="Anvi AI Plan My Day" width="85%"/>
  <br/>
  <em>Plan My Day — AI-assisted daily scheduling and task organization</em>
</p>

<p align="center">
  <img src="docs/images/write-email-dark-theme.png" alt="Anvi AI Write an Email in Dark Theme" width="85%"/>
  <br/>
  <em>Write an Email — AI-generated professional email template in Dark Theme</em>
</p>

🛠️ Technology Stack
Technology	Purpose
Python	Backend development
FastAPI	REST API and web application framework
LangChain	LLM integration and conversation message management
Groq API	Fast LLM inference
openai/gpt-oss-120b	Configured language model
HTML5	Frontend structure
CSS3	Styling, animations, and responsive design
JavaScript	Chat interactions and API communication
Jinja2	Server-side HTML template rendering
python-dotenv	Environment variable management
Uvicorn	ASGI application server
🏗️ System Architecture

Anvi AI follows a client-server architecture. The browser communicates with the FastAPI backend, which validates requests and interacts with the configured language model through LangChain.

mermaid
flowchart TD
    A[User] --> B[Web Browser]
    B --> C[HTML / CSS / JavaScript]
    C --> D[Session Management]
    D -->|POST /api/chat| E[FastAPI Backend]
    E --> F[Request Validation]
    F --> G[LangChain Integration]
    G --> H[System Prompt + Chat History]
    H --> I[Groq API]
    I --> J[GPT-OSS-120B]
    J --> G
    G --> K[AI Response]
    K --> E
    E -->|JSON Response| C
    C --> L[Display Chat Message]

Conversation Workflow
The user enters a message through the chatbot interface.
JavaScript generates or retrieves a unique session ID from browser session storage.
The frontend sends the message and session ID to the FastAPI /api/chat endpoint.
FastAPI validates the request and forwards it to the LLM integration.
LangChain combines the system prompt, recent conversation history, and the new user message.
Groq processes the request using the configured openai/gpt-oss-120b model.
The generated response is added to the session's conversation history.
FastAPI returns the response as JSON, and JavaScript displays it in the chat interface.
Conversation Memory

Conversation history is maintained in application memory using a Python dictionary.

Each browser session has a separate conversation history.
The latest 20 messages are retained per session.
Conversation history is not stored in a database.
All in-memory conversation data is lost when the server process restarts.
📁 Project Structure
text
Chatbot/
│
├── app/
│   ├── main.py                 # FastAPI application and API routes
│   ├── llm.py                  # LangChain, Groq and conversation logic
│   │
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css       # Styling and responsive design
│   │   │
│   │   ├── js/
│   │   │   └── script.js       # Frontend interactions and API calls
│   │   │
│   │   └── images/
│   │       └── anvi.png        # AI assistant avatar
│   │
│   └── templates/
│       └── index.html          # Main chatbot interface
│
├── docs/
│   └── images/                 # README project screenshots
│
├── .env.example                # Environment variable template
├── .gitignore
├── pyproject.toml
├── requirements.txt
└── README.md

⚙️ Installation and Setup
Prerequisites

Before running the application, ensure you have:

Python 3.14 or later, as specified in the project configuration.
Git installed on your system.
A Groq API key.
1. Clone the Repository
bash
git clone https://github.com/varnikaaa119-bit/Chatbot.git

cd Chatbot

2. Create a Virtual Environment
bash
python -m venv .venv


Activate the environment:

Windows PowerShell

powershell
.venv\Scripts\Activate.ps1


macOS / Linux

bash
source .venv/bin/activate

3. Install Dependencies
bash
python -m pip install --upgrade pip

pip install -r requirements.txt

4. Configure Environment Variables

Create a .env file in the project root directory.

env
GROQ_API_KEY=your_groq_api_key_here


Get your API key from the Groq Console.

Security Note: Never upload your actual .env file or expose your API key in frontend code or public repositories.

🚀 Running the Application

From the project root directory, execute:

bash
uvicorn app.main:app --reload


Once the server starts, open the application in your browser:

Service	URL
Anvi AI Application	http://127.0.0.1:8000
API Health Check	http://127.0.0.1:8000/health
Swagger UI	http://127.0.0.1:8000/docs
ReDoc	http://127.0.0.1:8000/redoc

Stop the development server using Ctrl + C.

📡 API Documentation

Anvi AI exposes REST API endpoints through FastAPI.

Available Endpoints
Method	Endpoint	Description
GET	/	Render the chatbot homepage
GET	/health	Check backend availability
POST	/api/chat	Generate an AI response
POST	/api/clear	Clear a session's conversation history
1. Chat Endpoint

Endpoint: POST /api/chat

Request Body:

json
{
  "message": "Explain artificial intelligence in simple words.",
  "session_id": "your-session-id"
}


Successful Response:

json
{
  "response": "Artificial intelligence is...",
  "status": "success"
}


Validation Rules:

Message length must be between 1 and 4,000 characters.
Empty or whitespace-only messages are rejected.
A valid session ID is required.
2. Clear Conversation Endpoint

Endpoint: POST /api/clear

Request Body:

json
{
  "session_id": "your-session-id"
}


Successful Response:

json
{
  "status": "success",
  "message": "Conversation cleared successfully."
}

Interactive API Documentation

FastAPI automatically generates interactive API documentation.

Swagger UI: http://127.0.0.1:8000/docs
ReDoc: http://127.0.0.1:8000/redoc
🎨 User Interface

The Anvi AI interface focuses on simplicity, usability, and an engaging conversational experience.

Its interface includes:

A branded sidebar with workspace navigation.
An AI assistant welcome screen with suggested prompts.
A dedicated chat area for user and AI messages.
An interactive message composer.
Animated typing feedback.
Light and dark visual themes.
Responsive layouts for smaller screens.
🧪 Testing and Verification

The project currently does not include an automated test suite.

The following manual checks can be performed:

Launch the FastAPI application.
Verify that the homepage loads correctly.
Send a message and check whether Anvi generates a response.
Ask a follow-up question to verify conversation context.
Switch between light and dark themes.
Test the suggested prompts.
Clear the conversation and verify that the chat interface resets.
Check the /health endpoint.
Test the layout on desktop and mobile screen sizes.

Automated backend and API testing can be added in future versions.

🗺️ Future Enhancements

The following improvements are planned for future development:

Persistent conversation storage using a database.
Conversation history and management.
User authentication and personalized accounts.
Message timestamps.
Copy and regenerate response functionality.
Improved API error handling and retry mechanisms.
Automated backend and frontend testing.
Rate limiting and stronger session security.
File upload and document-based question answering.
Production deployment and configuration.

These are planned enhancements and are not currently implemented.

🔐 Security and Limitations
API credentials are loaded from environment variables.
The .env file is excluded from version control.
Conversation history is stored in application memory rather than a persistent database.
Session IDs are generated on the client side and are not authentication credentials.
The application is currently intended as a development project rather than a production-hardened service.
Public deployment should include appropriate authentication, session ownership checks, rate limiting, HTTPS, and resource controls.
🤝 Contributing

Suggestions, improvements, and bug reports are welcome!

If you would like to contribute:

Fork the repository.
Create a new feature branch.
Make your changes.
Commit and push your changes.
Open a pull request describing your improvements.

Please read CONTRIBUTING.md before submitting contributions, if that file is available in the repository.

📄 License

No license has currently been selected for this repository.

Please contact the repository owner for permission before reusing or distributing the code.

👩‍💻 Author

Varnika

GitHub: @varnikaaa119-bit
Project Repository: Anvi AI — Chatbot

<p align="center">
<strong>⭐ If you find this project interesting, consider starring the repository!</strong>
<br/><br/>
<em>Anvi AI — Your intelligent companion for smarter conversations.</em>
</p>
