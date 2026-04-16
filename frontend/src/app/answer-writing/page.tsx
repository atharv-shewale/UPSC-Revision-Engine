'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { answerWritingAPI, AnswerWritingQuestion, AnswerEvaluation } from '@/lib/api-services';

export default function AnswerWritingPage() {
  const [questions, setQuestions] = useState<AnswerWritingQuestion[]>([]);
  const [selectedIdx, setSelectedIdx] = useState(0);
  const [answer, setAnswer] = useState('');
  const [evaluation, setEvaluation] = useState<AnswerEvaluation | null>(null);
  const [showTemplate, setShowTemplate] = useState(false);
  const [template, setTemplate] = useState('');
  const [wordCount, setWordCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [evaluating, setEvaluating] = useState(false);
  const [loadingTemplate, setLoadingTemplate] = useState(false);

  useEffect(() => {
    fetchQuestions();
  }, []);

  useEffect(() => {
    const words = answer.split(/\s+/).filter((w) => w.length > 0).length;
    setWordCount(words);
  }, [answer]);

  const fetchQuestions = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await answerWritingAPI.getQuestions(undefined, undefined);
      setQuestions(data || []);
      setSelectedIdx(0);
      setAnswer('');
      setEvaluation(null);
      setTemplate('');
      setShowTemplate(false);
    } catch (err) {
      console.error('Error fetching questions:', err);
      setError('Failed to load questions. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const generateTemplate = async () => {
    if (questions.length === 0) return;
    const question = questions[selectedIdx];

    try {
      setLoadingTemplate(true);
      setError(null);
      const templateData = await answerWritingAPI.getQuestionTemplate(question.id);
      const templateText = `**ANSWER TO: ${question.question_text}**

**INTRODUCTION:**
${templateData.model_intro_points?.map((p: string) => `- ${p}`).join('\n') || '- Start with a hook or key definition\n- Briefly state your main argument\n- Mention the scope of your answer'}

**BODY:**
${templateData.model_body_structure || '- Point 1: Explanation with examples\n- Point 2: Supporting evidence\n- Point 3: Analysis or counterargument'}

**CONCLUSION:**
${templateData.model_conclusion || '- Summarize key points\n- Restate your thesis\n- Forward-looking statement or suggestion'}

**KEY DIMENSIONS:**
${templateData.key_dimensions?.map((d: string) => `- ${d}`).join('\n') || ''}

**MARKS:** ${question.marks}
**TIME LIMIT:** ${question.time_limit_minutes} minutes`;

      setTemplate(templateText);
      setShowTemplate(true);
    } catch (err) {
      console.error('Error generating template:', err);
      setError('Failed to generate template. Please try again.');
    } finally {
      setLoadingTemplate(false);
    }
  };

  const evaluateAnswer = async () => {
    if (!answer.trim()) {
      alert('Please write an answer first!');
      return;
    }

    if (questions.length === 0) return;
    const question = questions[selectedIdx];

    try {
      setEvaluating(true);
      setError(null);
      const result = await answerWritingAPI.evaluateAnswer(question.id, answer, question.marks);
      setEvaluation(result);
    } catch (err) {
      console.error('Error evaluating answer:', err);
      setError('Failed to evaluate answer. Please try again.');
    } finally {
      setEvaluating(false);
    }
  };

  const copyTemplate = () => {
    navigator.clipboard.writeText(template);
    alert('Template copied to clipboard!');
  };

  const selectQuestion = (idx: number) => {
    setSelectedIdx(idx);
    setAnswer('');
    setEvaluation(null);
    setShowTemplate(false);
  };

  if (loading) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="loading-state">Loading Answer Writing...</div>
          </div>
        </div>
      </div>
    );
  }

  if (error && questions.length === 0) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="error-state" style={{ padding: '20px', color: '#ff6b6b', textAlign: 'center' }}>
              {error}
              <br />
              <button 
                onClick={fetchQuestions}
                style={{ marginTop: '10px', padding: '8px 16px', cursor: 'pointer' }}
              >
                Try Again
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  const currentQuestion = questions[selectedIdx];

  return (
    <div className="dashboard-wrapper">
      <div className="dashboard-container">
        <Sidebar />
        <div className="main-content">
          <div className="page-header">
            <Link href="/dashboard" className="back-link">
              ← Dashboard
            </Link>
            <h1 className="page-title">✍️ Mains Answer Writing</h1>
          </div>

          <div className="answer-writing-grid">
            {/* Left Panel - Question Browser */}
            <div className="questions-panel glass-panel">
              <div className="panel-header">
                <h3 className="panel-title">Questions</h3>
                <span className="question-count">{questions.length}</span>
              </div>

              <div className="questions-container">
                {questions.map((q, idx) => (
                  <button
                    key={q.id}
                    className={`question-card ${selectedIdx === idx ? 'active' : ''}`}
                    onClick={() => selectQuestion(idx)}
                  >
                    <div className="card-header">
                      <span className="card-number">Q{idx + 1}</span>
                      <span className="card-marks">{q.marks} marks</span>
                    </div>
                    <p className="card-question">{q.question_text}</p>
                    <div className="card-meta">
                      <span className="meta-topic">{q.topic_tags?.[0] || 'General'}</span>
                      <span className="meta-difficulty">⭐ {'★'.repeat(parseInt(q.difficulty) || 1)}</span>
                    </div>
                  </button>
                ))}
              </div>
            </div>

            {/* Right Panel - Answer Editor & Evaluation */}
            <div className="answer-panel">
              {/* Question Display */}
              <div className="question-card-full glass-panel">
                <div className="question-info">
                  <h2 className="question-text">{currentQuestion.question_text}</h2>
                  <div className="question-stats">
                    <span className="stat">
                      <span className="stat-label">Marks:</span>
                      <span className="stat-value">{currentQuestion.marks}</span>
                    </span>
                    <span className="stat">
                      <span className="stat-label">Time:</span>
                      <span className="stat-value">{currentQuestion.time_limit_minutes} min</span>
                    </span>
                    <span className="stat">
                      <span className="stat-label">Topic:</span>
                      <span className="stat-value">{currentQuestion.topic_tags?.[0] || 'General'}</span>
                    </span>
                  </div>
                </div>

                <div className="answer-section-full">
                  <div className="answer-controls">
                    <h3 className="answer-label">Your Answer</h3>
                    <div className="controls-right">
                      <button
                        className="btn-template"
                        onClick={generateTemplate}
                      >
                        📋 Generate Template
                      </button>
                      <span className="word-stat">
                        {wordCount} words / {currentQuestion.marks * 20} recommended
                      </span>
                    </div>
                  </div>

                  {showTemplate && (
                    <div className="template-box glass-panel">
                      <div className="template-header">
                        <h4 className="template-title">Answer Template</h4>
                        <button className="btn-copy" onClick={copyTemplate}>
                          📋 Copy
                        </button>
                      </div>
                      <pre className="template-content">{template}</pre>
                    </div>
                  )}

                  <textarea
                    className="answer-editor"
                    value={answer}
                    onChange={(e) => setAnswer(e.target.value)}
                    placeholder="Write your answer here. Refer to the template for structure guidance..."
                  />

                  <div className="editor-actions">
                    <button
                      className="btn-evaluate-answer"
                      onClick={evaluateAnswer}
                      disabled={!answer.trim() || evaluating || loadingTemplate}
                    >
                      {evaluating ? '⏳ Evaluating...' : '🔍 Evaluate Answer'}
                    </button>
                    <button
                      className="btn-clear"
                      onClick={() => setAnswer('')}
                    >
                      Clear
                    </button>
                  </div>
                </div>
              </div>

              {/* Evaluation Results */}
              {evaluation && (
                <div className="evaluation-results glass-panel">
                  <h3 className="eval-title">📊 AI Evaluation Results</h3>

                  <div className="score-summary">
                    <div className="score-display">
                      <div className="main-score">
                        <span className="score-num">{evaluation.overall_score}</span>
                        <span className="score-out">/10</span>
                      </div>
                      <div className="score-band">
                        <span className="band-label">Band: </span>
                        <span className={`band-value band-${evaluation.band}`}>{evaluation.band}</span>
                      </div>
                    </div>

                    <div className="subscores">
                      <div className="subscore-item">
                        <span className="subscore-label">Intro Quality</span>
                        <span className="subscore-bar">
                          <span className="bar-fill" style={{ width: `${evaluation.introduction_quality * 10}%` }}></span>
                        </span>
                        <span className="subscore-value">{evaluation.introduction_quality}/10</span>
                      </div>
                      <div className="subscore-item">
                        <span className="subscore-label">Body Structure</span>
                        <span className="subscore-bar">
                          <span className="bar-fill" style={{ width: `${evaluation.body_structure * 10}%` }}></span>
                        </span>
                      <div className="subscore-item">
                        <span className="subscore-label">Introduction</span>
                        <span className="subscore-bar">
                          <span className="bar-fill" style={{ width: `${(evaluation.intro_score || 0) * 10}%` }}></span>
                        </span>
                        <span className="subscore-value">{evaluation.intro_score || 0}/10</span>
                      </div>
                      <div className="subscore-item">
                        <span className="subscore-label">Body</span>
                        <span className="subscore-bar">
                          <span className="bar-fill" style={{ width: `${(evaluation.body_score || 0) * 10}%` }}></span>
                        </span>
                        <span className="subscore-value">{evaluation.body_score || 0}/10</span>
                      </div>
                      <div className="subscore-item">
                        <span className="subscore-label">Conclusion</span>
                        <span className="subscore-bar">
                          <span className="bar-fill" style={{ width: `${(evaluation.conclusion_score || 0) * 10}%` }}></span>
                        </span>
                        <span className="subscore-value">{evaluation.conclusion_score || 0}/10</span>
                      </div>
                      <div className="subscore-item">
                        <span className="subscore-label">Language</span>
                        <span className="subscore-bar">
                          <span className="bar-fill" style={{ width: `${(evaluation.language_score || 0) * 10}%` }}></span>
                        </span>
                        <span className="subscore-value">{evaluation.language_score || 0}/10</span>
                      </div>
                    </div>
                  </div>

                  <div className="dimensions-section">
                    <h4 className="section-title">Missing Dimensions</h4>
                    <div className="dimensions-grid">
                      {(evaluation.missing_dimensions || []).length > 0 ? (
                        (evaluation.missing_dimensions || []).map((dim) => (
                          <div key={dim} className="dimension-item missed">
                            <span className="dim-icon">✗</span>
                            <span className="dim-name">{dim}</span>
                          </div>
                        ))
                      ) : (
                        <p className="no-missing">All dimensions covered well!</p>
                      )}
                    </div>
                  </div>

                  <div className="keywords-section">
                    <h4 className="section-title">Suggested Keywords</h4>
                    <div className="keywords-list">
                      {(evaluation.suggested_keywords || []).length > 0 ? (
                        (evaluation.suggested_keywords || []).map((kw, idx) => (
                          <span key={idx} className="keyword-badge">
                            {kw}
                          </span>
                        ))
                      ) : (
                        <p className="no-keywords">Good keyword coverage!</p>
                      )}
                    </div>
                  </div>

                  <div className="suggestions-section">
                    <h4 className="section-title">Suggestions for Improvement</h4>
                    <ul className="suggestions-list">
                      {(evaluation.improvement_suggestions || []).map((suggestion, idx) => (
                        <li key={idx} className="suggestion-item">
                          💡 {suggestion}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function Sidebar() {
  return (
    <div className="sidebar">
      <div className="sidebar-header">
        <h1 className="sidebar-title">UPSC Prep</h1>
        <p className="sidebar-subtitle">Revision Engine</p>
      </div>

      <nav className="sidebar-nav">
        <Link href="/dashboard" className="nav-item">
          <span className="nav-icon">📊</span>
          <span className="nav-label">Dashboard</span>
        </Link>
        <Link href="/revision" className="nav-item">
          <span className="nav-icon">🎴</span>
          <span className="nav-label">Flashcards</span>
        </Link>
        <Link href="/pyq" className="nav-item">
          <span className="nav-icon">📝</span>
          <span className="nav-label">PYQ</span>
        </Link>
        <Link href="/mcq" className="nav-item">
          <span className="nav-icon">❓</span>
          <span className="nav-label">MCQ Quiz</span>
        </Link>
        <Link href="/answer-writing" className="nav-item active">
          <span className="nav-icon">✍️</span>
          <span className="nav-label">Mains Answer</span>
        </Link>
        <Link href="/current-affairs" className="nav-item">
          <span className="nav-icon">📰</span>
          <span className="nav-label">Current Affairs</span>
        </Link>
        <Link href="/mock-test" className="nav-item">
          <span className="nav-icon">✅</span>
          <span className="nav-label">Mock Test</span>
        </Link>
        <Link href="/knowledge-graph" className="nav-item">
          <span className="nav-icon">🧠</span>
          <span className="nav-label">Knowledge Graph</span>
        </Link>
      </nav>

      <div className="sidebar-footer">
        <Link href="/profile" className="profile-link">
          <div className="profile-avatar">👤</div>
          <div className="profile-info">
            <p className="profile-name">Profile</p>
            <p className="profile-status">Level 2</p>
          </div>
        </Link>
      </div>
    </div>
  );
}
