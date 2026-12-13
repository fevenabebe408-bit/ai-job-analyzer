import { useState } from "react";
import CVUpload from "./CVUpload.jsx";
import JobResults from "./JobResults.jsx";
import Chatbot from "./Chatbot.jsx";

export default function App() {
  const [result, setResult] = useState(null);

  return (
    <div className="container">
      <h1>AI Job Analyzer</h1>
      <p className="sub">Upload your CV and get AI-powered job recommendations.</p>
      <CVUpload onResult={setResult} />
      {result && <JobResults result={result} />}
      <Chatbot cvId={result?.cv_id} />
    </div>
  );
}
