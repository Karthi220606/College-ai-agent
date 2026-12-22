# CampusPilot AI

**An LLM-powered college assistant built with Python, FastAPI, and Groq.**

CampusPilot AI is an intelligent college assistant designed to simplify access to academic information and campus services through natural language conversations. It integrates Large Language Models (LLMs) with predefined Python tools and college-specific data to answer queries and execute supported operations.

The project explores practical AI engineering concepts, including LLM integration, tool calling, structured data retrieval, API development, and agent workflows.

## Key Features

- **Conversational AI:** Processes natural-language queries about college information.
- **Tool-Calling Agent:** Connects LLM decisions to predefined Python functions for supported tasks.
- **Campus Navigation:** Helps users locate academic departments, classrooms, laboratories, and campus facilities.
- **Academic Assistance:** Supports timetable, attendance, and assignment-related queries.
- **College Knowledge Retrieval:** Retrieves college-specific information from a structured knowledge source.
- **Canteen Services:** Provides food information, price lists, and price comparisons.
- **REST API Integration:** Exposes backend functionality through FastAPI.

## System Architecture

CampusPilot AI follows a tool-based agent workflow.

```text
                    User Query
                        |
                        v
                 FastAPI Backend
                        |
                        v
                   Groq LLM
                        |
                        v
                Tool Selection
                        |
                        v
              Python Tool Execution
                        |
             +----------+----------+
             |                     |
             v                     v
       College Data          Application Logic
       Knowledge Base        and JSON Data
             |                     |
             +----------+----------+
                        |
                        v
                 Tool Result
                        |
                        v
                LLM Response
                        |
                        v
                  User Answer
```

The LLM interprets the request and selects an available tool when required. The backend executes the corresponding function, processes its result, and returns a natural-language response.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic and tool implementation |
| FastAPI | Backend API development |
| Groq API | Large Language Model inference |
| LLM Tool Calling | Connecting natural-language requests to Python functions |
| JSON | Structured data storage and exchange |
| Uvicorn | ASGI server |

## Project Structure

```text
College-ai-agent/
├── backend/
│   ├── app.py
│   ├── collegeai.py
│   ├── college_data.txt
│   ├── requirements.txt
│   └── .env
├── .gitignore
└── README.md
```

*Update this structure to match the actual files in your repository. The `.env` file is local configuration and must not be committed to GitHub.*

## Getting Started

### Prerequisites

- Python 3.11 or a compatible Python version supported by your dependencies
- A Groq API key
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Karthi220606/College-ai-agent.git
cd College-ai-agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r backend/requirements.txt
```

### 4. Configure environment variables

Create a `.env` file inside the `backend` directory:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Generate an API key from the [Groq Console](https://console.groq.com/keys) and replace the placeholder with your key.

Keep your API key private. Never commit `.env` to version control.

### 5. Start the application

If `app.py` contains your FastAPI instance named `app`, run the following from the repository root:

```bash
uvicorn backend.app:app --reload
```

Adjust the module path if your entry point differs.

### 6. Access the API

Once the server is running:

- API base URL: `http://127.0.0.1:8000`
- Interactive API documentation: `http://127.0.0.1:8000/docs`

## Configuration

| Environment variable | Description |
|---|---|
| `GROQ_API_KEY` | Authenticates requests to the Groq API |

Additional configuration may be required depending on the tools and services enabled in your implementation.

## Engineering Highlights

- Integrated an LLM with application-defined tools to support task-oriented interactions.
- Separated language-model reasoning from Python function execution.
- Used structured college data to support domain-specific responses.
- Designed backend endpoints to make college assistant functionality accessible through APIs.
- Explored an extensible architecture for adding more campus services.

## Future Improvements

- Retrieval-Augmented Generation (RAG) for searching larger college documents.
- Persistent database integration for academic and campus information.
- Authentication and role-based access for students, faculty, and administrators.
- Automated evaluation of response accuracy and tool selection.
- Frontend chat interface and conversation history.

*These are planned improvements, not claims about currently implemented functionality.*

## Security

- Store API keys in environment variables.
- Exclude `.env`, virtual environments, and generated files from Git.
- Validate user inputs and handle tool execution errors.
- Avoid exposing private student or institutional data in responses or logs.

## Author

**Karthik**

- GitHub: [@Karthi220606](https://github.com/Karthi220606)

## License

A license can be added when you decide the terms under which others may use and distribute this project.
