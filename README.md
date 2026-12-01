TARA - [ Techolas AI Retrieval Agent ]

An AI-powered assistant built using Django and LangChain, designed to help users access real-time job opportunities, company information, and other relevant information through natural language conversations.



<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/0de30a60-07d4-4673-97ed-3db601349dbe" />

<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/24bf1621-043a-46f3-8b76-39350046d8a4" />



The application uses an agent-based architecture with specialized tools to retrieve information from external sources and provide responses based on the available data.

«Project Status: Under Development 🚧

This project is currently under development. Some features and integrations are still being implemented and tested.»

Overview

The Infopark AI Assistant aims to provide a unified conversational interface where users can ask questions about job vacancies, company details, and other relevant information.

Instead of manually browsing multiple pages, users can interact with the AI assistant using natural language. The AI agent identifies the user's request and uses the appropriate tools to retrieve the required information.

Key Features

1. AI-Powered Job Search

- Search job vacancies listed on Infopark Kochi.
- Retrieve recently posted job opportunities.
- Find jobs posted today or within a specific period.
- Identify expired and active job listings.
- Retrieve job deadlines and other available job information.
- Get complete job descriptions using individual job links.

2. Company Information Retrieval

- Answer questions about companies.
- Retrieve relevant company-related information using available tools.
- Support natural language queries about company details.
- Extendable to additional company information sources.

3. Tool-Based AI Agent

- Uses LangChain to build an AI agent.
- Dynamically selects tools based on user queries.
- Supports multiple tools for different information retrieval tasks.
- Combines retrieved information with AI-generated conversational responses.

4. Web Scraping

- Uses Python Requests to fetch website content.
- Uses BeautifulSoup to parse HTML pages.
- Extracts job listings from Infopark Kochi.
- Retrieves additional information from individual job detail pages.

5. Django Web Application

- Django-based backend architecture.
- Web interface for interacting with the AI assistant.
- Integration between application views and AI agent functionality.

System Architecture

The intended application workflow:

             User
               |
               v
         Django Web UI
               |
               v
         Django Views
               |
               v
          LangChain
           AI Agent
               |
        Tool Selection
               |
       +-------+-------+
       |               |
       v               v
  Job Search Tool  Company Info Tool
       |               |
       v               v
  Infopark Website  Company Sources
       |               |
       +-------+-------+
               |
               v
       Retrieved Information
               |
               v
        AI Agent Response
               |
               v
           User

Note: This represents the intended architecture. The complete integration and execution flow are still under development.

Technology Stack

Technology| Purpose
Python| Core programming language
Django| Web application framework
LangChain| AI agent development
LLM API| Natural language understanding and responses
BeautifulSoup| HTML parsing and web scraping
Requests| Fetching website content
HTML, CSS, JavaScript| Frontend development

Project Structure

project/
│
├── manage.py
├── requirements.txt
│
├── app/
│   ├── views.py
│   ├── urls.py
│   └── ...
│
├── agents/
│   ├── agent.py
│   └── ...
│
├── tools/
│   ├── job_scraper.py
│   ├── company_tools.py
│   └── ...
│
├── templates/
│
└── static/

The structure above is illustrative and may differ from the current implementation.

Installation and Setup

1. Clone the Repository

git clone <YOUR_GITHUB_REPOSITORY_URL>
cd <PROJECT_FOLDER>

2. Create a Virtual Environment

python -m venv env

Activate the environment:

Windows

env\Scripts\activate

Linux / macOS

source env/bin/activate

3. Install Dependencies

pip install -r requirements.txt

4. Configure Environment Variables

Create a ".env" file in the project root and add the required API credentials.

LLM_API_KEY=your_api_key

Use the actual environment variable names required by your implementation.

5. Run the Django Application

python manage.py migrate
python manage.py runserver

Open the application:

http://127.0.0.1:8000/

Future Improvements

- Complete integration of Django views with the LangChain agent.
- Improve real-time job fetching and data extraction.
- Add more company information sources.
- Introduce additional specialized AI tools.
- Improve job filtering and search accuracy.
- Enhance error handling and response reliability.
- Improve frontend experience and job result presentation.
- Add testing and deployment support.

Project Status

This project is an ongoing development of a multi-purpose AI assistant.

The goal is to build a conversational AI application capable of retrieving useful information from different sources through specialized tools, rather than functioning as a simple chatbot.

More features, tools, and integrations will be added as development progresses.

---

Developed using Python, Django, LangChain and Agentic AI.
