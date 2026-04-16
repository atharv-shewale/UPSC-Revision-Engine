'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { mcqAPI, MCQQuestion } from '@/lib/api-services';

interface AttemptResult {
  question_id: number;
  selected_option: string;
  is_correct: boolean;
  time_taken: number;
  marks_obtained?: number;
  explanation?: string;
}

export default function MCQPage() {
  const [questions, setQuestions] = useState<MCQQuestion[]>([]);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [selectedAnswer, setSelectedAnswer] = useState<string | null>(null);
  const [answered, setAnswered] = useState(false);
  const [showExplanation, setShowExplanation] = useState(false);
  const [results, setResults] = useState<AttemptResult[]>([]);
  const [showResults, setShowResults] = useState(false);
  const [timeLeft, setTimeLeft] = useState(300);
  const [timerActive, setTimerActive] = useState(true);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [quizMode, setQuizMode] = useState<'start' | 'quiz' | 'results'>('start');
  const [hints, setHints] = useState<{ [key: number]: boolean }>({});
  const [submittingAnswer, setSubmittingAnswer] = useState(false);

  useEffect(() => {
    if (quizMode === 'start') {
      setLoading(false);
    } else {
      fetchQuestions();
    }
  }, [quizMode]);

  useEffect(() => {
    if (!timerActive || quizMode !== 'quiz') return;

    const timer = setInterval(() => {
      setTimeLeft((prev) => {
        if (prev <= 1) {
          submitQuiz();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(timer);
  }, [timerActive, quizMode]);

  const fetchQuestions = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await mcqAPI.generateMCQSet('Polity', 'medium', 10, 'Prelims');
      setQuestions(data || []);
      setCurrentIdx(0);
      setSelectedAnswer(null);
      setAnswered(false);
      setShowExplanation(false);
      setResults([]);
      setTimeLeft(300);
      setTimerActive(true);
      setShowResults(false);
    } catch (err) {
      console.error('Error fetching MCQ questions:', err);
      setError('Failed to load MCQ questions. Please try again.');
    } finally {
      setLoading(false);
    }
  };
      setSelectedAnswer(null);
      setAnswered(false);
      setShowExplanation(false);
      setResults([]);
      setTimeLeft(300);
      setTimerActive(true);
      setShowResults(false);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleAnswerSelect = async (optionId: string) => {
    if (!answered && !submittingAnswer && questions[currentIdx]) {
      try {
        setSubmittingAnswer(true);
        setSelectedAnswer(optionId);
        setAnswered(true);
        setShowExplanation(true);

        // Submit answer to API to get detailed response
        const response = await mcqAPI.submitMCQAnswer(
          questions[currentIdx].id,
          optionId,
          300 - timeLeft,
          hints[currentIdx] ? true : false,
          false
        );

        const result: AttemptResult = {
          question_id: questions[currentIdx].id,
          selected_option: optionId,
          is_correct: response.is_correct,
          time_taken: 300 - timeLeft,
          marks_obtained: response.marks_obtained,
          explanation: response.explanation,
        };
        setResults([...results, result]);
      } catch (err) {
        console.error('Error submitting answer:', err);
        setError('Failed to submit answer. Please try again.');
      } finally {
        setSubmittingAnswer(false);
      }
    }
  };

  const handleNextQuestion = () => {
    if (currentIdx < questions.length - 1) {
      setCurrentIdx(currentIdx + 1);
      setSelectedAnswer(null);
      setAnswered(false);
      setShowExplanation(false);
      setHints({});
    } else {
      submitQuiz();
    }
  };

  const submitQuiz = () => {
    setTimerActive(false);
    setShowResults(true);
    setQuizMode('results');
  };

  const toggleHint = () => {
    setHints({
      ...hints,
      [currentIdx]: !hints[currentIdx],
    });
  };

  const restartQuiz = () => {
    setQuizMode('start');
    setCurrentIdx(0);
    setSelectedAnswer(null);
    setAnswered(false);
    setShowExplanation(false);
    setResults([]);
    setTimeLeft(300);
    setTimerActive(false);
    setShowResults(false);
    setHints({});
  };

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const correctAnswers = results.filter((r) => r.is_correct).length;
  const accuracy = results.length > 0 ? ((correctAnswers / results.length) * 100).toFixed(1) : 0;

  if (loading) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="loading-state">Loading MCQ Quiz...</div>
          </div>
        </div>
      </div>
    );
  }

  if (error && quizMode !== 'quiz') {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="error-state" style={{ padding: '20px', color: '#ff6b6b', textAlign: 'center' }}>
              {error}
              <br />
              <button 
                onClick={() => window.location.reload()}
                style={{ marginTop: '10px', padding: '8px 16px', cursor: 'pointer' }}
              >
                Retry
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (quizMode === 'start') {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="page-header">
              <Link href="/dashboard" className="back-link">
                ← Dashboard
              </Link>
              <h1 className="page-title">❓ MCQ Quiz</h1>
            </div>

            <div className="quiz-start-screen glass-panel">
              <div className="start-content">
                <h2 className="start-title">Welcome to MCQ Quiz!</h2>
                <p className="start-description">
                  Test your knowledge with adaptive multiple choice questions.
                </p>

                <div className="quiz-features">
                  <div className="feature">
                    <span className="feature-icon">⏱️</span>
                    <div className="feature-text">
                      <h4>Timed Quiz</h4>
                      <p>5 minutes for 10 questions</p>
                    </div>
                  </div>

                  <div className="feature">
                    <span className="feature-icon">💡</span>
                    <div className="feature-text">
                      <h4>Eliminator Hints</h4>
                      <p>Smart hints for options</p>
                    </div>
                  </div>

                  <div className="feature">
                    <span className="feature-icon">📊</span>
                    <div className="feature-text">
                      <h4>Performance Report</h4>
                      <p>Detailed analysis</p>
                    </div>
                  </div>

                  <div className="feature">
                    <span className="feature-icon">🎯</span>
                    <div className="feature-text">
                      <h4>Adaptive Learning</h4>
                      <p>Based on weak areas</p>
                    </div>
                  </div>
                </div>

                <button
                  className="btn-start-quiz"
                  onClick={() => {
                    setQuizMode('quiz');
                  }}
                >
                  Start Quiz Now 🚀
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (showResults) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="page-header">
              <Link href="/dashboard" className="back-link">
                ← Dashboard
              </Link>
              <h1 className="page-title">📊 Quiz Results</h1>
            </div>

            <div className="results-screen glass-panel">
              <div className="results-summary">
                <div className="score-display">
                  <div className="score-circle">
                    <span className="score-number">{correctAnswers}/{results.length}</span>
                    <span className="score-label">Correct</span>
                  </div>
                  <div className="accuracy-display">
                    <p className="accuracy-label">Accuracy</p>
                    <p className="accuracy-value">{accuracy}%</p>
                  </div>
                </div>

                <div className="performance-band">
                  <p className="band-label">
                    {accuracy >= 80 ? '🎉 Excellent!' : accuracy >= 60 ? '👍 Good' : accuracy >= 40 ? '📈 Average' : '📚 Keep Practicing'}
                  </p>
                </div>
              </div>

              <div className="results-breakdown">
                <h3 className="breakdown-title">Question-by-Question Analysis</h3>
                <div className="results-list">
                  {questions.map((q, idx) => {
                    const result = results[idx];
                    const optionMap: Record<string, string> = { a: q.option_a, b: q.option_b, c: q.option_c, d: q.option_d };
                    return (
                      <div key={q.id} className={`result-item ${result?.is_correct ? 'correct' : 'incorrect'}`}>
                        <div className="result-indicator">{result?.is_correct ? '✓' : '✗'}</div>
                        <div className="result-content">
                          <p className="result-question">{q.question_text}</p>
                          <p className="result-answer">
                            Your answer: {optionMap[result?.selected_option || 'a']}
                          </p>
                          {!result?.is_correct && (
                            <p className="result-correct">
                              Expected: {result?.explanation || 'See explanation'}
                            </p>
                          )}
                        </div>
                        <div className="result-meta">
                          <span className="time-badge">{result?.time_taken}s</span>
                          <span className="topic-badge">{q.topic_tag}</span>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>

              <div className="results-actions">
                <button className="btn-restart" onClick={restartQuiz}>
                  Retake Quiz
                </button>
                <Link href="/dashboard" className="btn-dashboard">
                  Back to Dashboard
                </Link>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Quiz Mode
  const currentQuestion = questions[currentIdx];
  const isLastQuestion = currentIdx === questions.length - 1;

  return (
    <div className="dashboard-wrapper">
      <div className="dashboard-container">
        <Sidebar />
        <div className="main-content">
          <div className="quiz-header glass-panel">
            <div className="quiz-progress">
              <span className="progress-label">Question {currentIdx + 1} of {questions.length}</span>
              <div className="progress-bar">
                <div className="progress-fill" style={{ width: `${((currentIdx + 1) / questions.length) * 100}%` }}></div>
              </div>
            </div>

            <div className="quiz-controls">
              <div className="timer-display">
                <span className={`time-value ${timeLeft <= 60 ? 'warning' : ''}`}>{formatTime(timeLeft)}</span>
                <span className="time-label">remaining</span>
              </div>
              <button className="btn-submit-quiz" onClick={submitQuiz}>
                Submit Quiz
              </button>
            </div>
          </div>

          <div className="quiz-content glass-panel">
            <div className="question-section">
              <h2 className="quiz-question">{currentQuestion.question_text}</h2>
              <div className="question-meta-tags">
                <span className="meta-tag topic">{currentQuestion.topic_tag}</span>
                <span className="meta-tag difficulty">⭐ {'★'.repeat(parseInt(currentQuestion.difficulty) || 1)}</span>
              </div>
            </div>

            <div className="options-section">
              <div className="options-grid">
                {[
                  { id: 'a', text: currentQuestion.option_a },
                  { id: 'b', text: currentQuestion.option_b },
                  { id: 'c', text: currentQuestion.option_c },
                  { id: 'd', text: currentQuestion.option_d },
                ].map((option) => (
                  <button
                    key={option.id}
                    className={`option-btn ${selectedAnswer === option.id ? 'selected' : ''}`}
                    onClick={() => handleAnswerSelect(option.id)}
                    disabled={answered || submittingAnswer}
                  >
                    <span className="option-indicator">{option.id.toUpperCase()}</span>
                    <span className="option-text">{option.text}</span>
                  </button>
                ))}
              </div>
            </div>

            {showExplanation && results.length > currentIdx && (
              <div className="explanation-section">
                <div className="explanation-box">
                  <h4 className="explanation-title">✓ Explanation</h4>
                  <p className="explanation-text">{results[currentIdx]?.explanation || 'Explanation not available'}</p>
                </div>

                <button className="btn-hint" onClick={toggleHint}>
                  💡 {hints[currentIdx] ? 'Hide Hint' : 'Show Hint'}
                </button>

                {hints[currentIdx] && (
                  <div className="hint-section">
                    <p className="hint-text">{currentQuestion.eliminator_hint || 'Hint not available'}</p>
                  </div>
                )}
              </div>
            )}

            <div className="quiz-navigation">
              <button
                className="nav-btn prev"
                onClick={() => {
                  if (currentIdx > 0) setCurrentIdx(currentIdx - 1);
                  setSelectedAnswer(null);
                  setAnswered(false);
                  setShowExplanation(false);
                }}
                disabled={currentIdx === 0}
              >
                ← Previous
              </button>

              <button
                className="nav-btn next"
                onClick={handleNextQuestion}
                disabled={!answered}
              >
                {isLastQuestion ? 'Submit Quiz' : 'Next →'}
              </button>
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
        <Link href="/mcq" className="nav-item active">
          <span className="nav-icon">❓</span>
          <span className="nav-label">MCQ Quiz</span>
        </Link>
        <Link href="/answer-writing" className="nav-item">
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
