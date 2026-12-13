export default function JobResults({ result }) {
  return (
    <div className="card">
      <h2>2. Your skills</h2>
      <div className="tags">
        {result.skills.length === 0 && <span>No skills detected</span>}
        {result.skills.map((s) => <span key={s} className="tag">{s}</span>)}
      </div>

      <h2>3. Recommended jobs</h2>
      {result.recommendations.map((job) => (
        <div key={job.id} className="job">
          <div className="job-head">
            <div>
              <strong>{job.title}</strong> <span className="muted">· {job.company}</span>
              <div className="muted small">Category: {job.category}</div>
            </div>
            <div className="match">{job.match}%</div>
          </div>
          <p>{job.description}</p>
          <div className="tags">
            {job.matched_skills.map((s) => <span key={s} className="tag ok">{s}</span>)}
            {job.missing_skills.map((s) => <span key={s} className="tag miss">{s}</span>)}
          </div>
        </div>
      ))}
    </div>
  );
}
