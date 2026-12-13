AI Job Analyzer
A web application that analyzes an uploaded CV, identifies skills, and recommends relevant jobs from the jobs stored by the application. It also includes a simple career-help chatbot.
Features
- CV upload: Upload a CV in PDF, DOCX, or TXT format.
- CV validation: Checks whether the uploaded document looks like a CV.
- Skill extraction: Detects skills by matching CV text against the project's built-in skills list.
- Job recommendations: Ranks available jobs using TF-IDF text similarity, skill overlap, and K-Means job clustering.
- Match details: Shows a match percentage, matched skills, missing skills, and a category for each recommendation.
- Career chatbot: After a CV is uploaded, ask about detected skills, job recommendations, or skills to learn.
- Job data: The backend seeds its job collection from backend/jobs_seed.py when no jobs are present.
- Optional Firebase Firestore: Uses Firestore when a Firebase service-account key is configured; otherwise it uses temporary in-memory storage.
Important: The recommendation engine is a local machine-learning/text-matching implementation. The chatbot uses predefined response logic in backend/ml_engine.py; it does not currently call an external generative-AI API.

Technology Stack
Part	Technologies
Frontend	React, Vite, JavaScript, CSS
Backend	Python, FastAPI, Uvicorn
CV processing	pdfplumber, python-docx
Recommendation engine	scikit-learn, NumPy, TF-IDF, cosine similarity, K-Means
Optional database	Firebase Admin SDK, Cloud Firestore


Project Structure
ai-job-analyzer/
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── CVUpload.jsx
│   │   ├── JobResults.jsx
│   │   ├── Chatbot.jsx
│   │   ├── api.js
│   │   ├── main.jsx
│   │   └── styles.css
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── backend/
│   ├── main.py
│   ├── ml_engine.py
│   ├── skills.py
│   ├── firebase_db.py
│   ├── jobs_seed.py
│   ├── requirements.txt
│   └── .env.example
└── README.md
Requirements
Install these before running the project:
- Python 3.10 or newer
- Node.js and npm
- Git (optional, for cloning the repository)
Installation and Setup
Open two terminals in the project directory: one for the backend and one for the frontend.
1. Set up the backend
cd backend
Create and activate a virtual environment.

Windows PowerShell:
python -m venv venv
.env\Scripts\Activate.ps1
Windows Command Prompt:
python -m venv venv
venv\Scripts\activate
macOS / Linux:
python3 -m venv venv
source venv/bin/activate
Install the Python dependencies:
pip install -r requirements.txt
Create your environment file by copying the example:

Windows PowerShell:
Copy-Item .env.example .env
macOS / Linux / Git Bash:
cp .env.example .env
Start the backend:
uvicorn main:app --reload --host 0.0.0.0 --port 8000
The backend runs at http://localhost:8000.

Interactive API documentation is available at http://localhost:8000/docs.
2. Set up the frontend
Open a second terminal:
cd frontend
npm install
Create the frontend environment file.

Windows PowerShell:
Copy-Item .env.example .env
macOS / Linux / Git Bash:
cp .env.example .env
For local development, the example API URL is:
VITE_API_URL=http://localhost:8000
Start the frontend:
npm run dev
Open the local URL printed by Vite in your browser (usually http://localhost:5173).
Firebase Firestore Setup (Optional)
The backend can run without Firebase by using in-memory storage. In-memory data is temporary and is lost when the backend process restarts.

To use Firestore:
1. Create or open a project in the Firebase Console.
2. Enable Cloud Firestore.
3. Create a service-account key from Project settings → Service accounts.
4. Save the downloaded JSON key inside the backend directory as serviceAccountKey.json.
5. In backend/.env, set:
   FIREBASE_KEY_PATH=serviceAccountKey.json
6. Restart the backend.
Security: Never commit .env, serviceAccountKey.json, or any other private credentials to GitHub. Keep service-account keys private. The service-account key is not included in this project archive.
How to Use
1. Start the backend and frontend.
2. Open the frontend in your browser.
3. Select a CV file in PDF, DOCX, or TXT format.
4. Wait for the backend to extract the text and analyze it.
5. Review the detected skills and job recommendations.
6. Use the chatbot to ask about your skills, job matches, or skills you could learn.
The CV validator uses text length and common CV section/contact indicators. A document may be rejected if it contains too little extractable text (for example, a scanned PDF without selectable text).
Backend API
Method	Endpoint	Purpose
GET	/health	Checks whether the backend is running and reports whether Firebase is in use.
GET	/jobs	Returns the available jobs.
POST	/upload-cv	Accepts a CV file and returns extracted skills and recommendations.
GET	/recommend/{cv_id}	Gets recommendations for a previously uploaded CV.
POST	/chat	Sends a chatbot message.


Chat request example
{
  "message": "What skills did you find in my CV?",
  "cv_id": "YOUR_CV_ID"
}
Troubleshooting
- Frontend cannot connect to backend: Confirm that the backend is running on port 8000 and that VITE_API_URL in frontend/.env points to the correct backend URL. Restart Vite after changing .env.
- CV upload returns 404 or a network error: Confirm the backend is running and check the API URL. The upload endpoint is POST /upload-cv.
- Unsupported file type: Use PDF, DOCX, or TXT.
- CV is not recognized: Make sure the document contains selectable text and typical CV sections such as education, experience, or skills.
- Firebase is not configured: This is okay for local testing; the backend falls back to in-memory storage. Data will not persist after a restart.
- Port already in use: Stop the other process using the port or run the service on a different available port and update the frontend API URL accordingly.
Current Project Notes
- The built-in job records are defined in backend/jobs_seed.py.
- The skill vocabulary is defined in backend/skills.py; add terms there to expand keyword-based skill detection.
- The current chatbot is rule-based and provides a limited set of supported response types.
- The backend currently allows cross-origin requests from any origin for development. Restrict CORS origins before deploying publicly.
- This project is an educational/demo tool. Its match percentages are estimates from text and skill overlap, not guarantees of job suitability or hiring outcomes.
License
No license file is included in this archive. Add a LICENSE file if you intend to publish the project with a specific open-source license.
