'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { mcqAPI, MCQQuestion } from '@/lib/api-services';

interface MCQOption {
  letter: string;
  text: string;
}

interface AttemptResult {
  questionId: number;
  selectedOption: string;
  isCorrect: boolean;
  marksObtained: number;
  explanation: string;
}

type Mode = 'start' | 'quiz' | 'results';

export default function MCQPage() {
  const [mode, setMode] = useState<Mode>('start');
  const [questions, setQuestions] = useState<MCQQuestion[]>([]);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [selectedTopic, setSelectedTopic] = useState('Polity');
  const [selectedDifficulty, setSelectedDifficulty] = useState('medium');
  const [selectedAnswers, setSelectedAnswers] = useState<Record<number, string>>({});
  const [results, setResults] = useState<AttemptResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [timeRemaining, setTimeRemaining] = useState(300);
  const [showTimer, setShowTimer] = useState(true);

  useEffect(() => {
    if (mode === 'quiz' && timeRemaining > 0) {
      const timer = setTimeout(() => setTimeRemaining(timeRemaining - 1), 1000);
      return () => clearTimeout(timer);
    } else if (mode === 'quiz' && timeRemaining === 0) {
      handleSubmitQuiz();
    }
  }, [mode, timeRemaining]);

  const handleStartQuiz = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await mcqAPI.generateMCQSet(
        selectedTopic,
        selectedDifficulty,
        10,
        'Prelims'
      );
      setQuestions(response.questions || []);
      setSelectedAnswers({});
      setResults([]);
      setTimeRemaining(300);
      setMode('quiz');
    } catch (err) {
      console.error('Error starting quiz:', err);
      setError('Failed to load MCQ questions. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleSelectAnswer = (option: string) => {
    const questionId = questions[currentQuestionIndex]?.id;
    setSelectedAnswers((prev) => ({
      ...prev,
      [questionId]: option,
    }));
  };

  const handleNextQuestion = () => {
    if (currentQuestionIndex < questions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
    }
  };

  const handlePreviousQuestion = () => {
    if (currentQuestionIndex > 0) {
      setCurrentQuestionIndex(currentQuestionIndex - 1);
    }
  };

  const handleSubmitQuiz = async () => {
    try {
      setLoading(true);
      setError(null);

      const newResults: AttemptResult[] = [];

      for (const question of questions) {
        const selectedOption = selectedAnswers[question.id] || '';

        try {
          const response = await mcqAPI.submitMCQAnswer(
            question.id,
            selectedOption,
            30,
            false,
            false
          );

          newResults.push({
            questionId: question.id,
            selectedOption: response.correct_option || selectedOption,
            isCorrect: response.is_correct || false,
            marksObtained: response.marks_obtained || 0,
            explanation: response.explanation || 'No explanation available',
          });
        } catch (err) {
          console.error(`Error submitting question ${question.id}:`, err);
          newResults.push({
            questionId: question.id,
            selectedOption: selectedOption || 'Not answered',
            isCorrect: false,
            marksObtained: 0,
            explanation: 'Error evaluating answer',
          });
        }
      }

      setResults(newResults);
      setMode('results');
    } catch (err) {
      console.error('Error submitting quiz:', err);
      setError('Failed to submit quiz. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const calculateStats = () => {
    const totalMarks = results.reduce((sum, r) => sum + r.marksObtained, 0);
    const correctCount = results.filter((r) => r.isCorrect).length;
    const accuracy = (correctCount / results.length * 100).toFixed(1);
    return { totalMarks, correctCount, accuracy };
  };

  if (mode === 'start') {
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

            {error && <div className="error-alert">{error}</div>}

            <div className="mcq-start-container glass-panel">
              <div className="start-header">
                <h2 className="start-title">Adaptive MCQ Quiz</h2>
                <p className="start-subtitle">
                  Test your knowledge with AI-generated questions tailored to your learning
                </p>
              </div>

              <div className="quiz-config">
                <div className="config-section">
                  <label className="config-label">Select Topic</label>
                  <select
                    className="config-select"
                    value={selectedTopic}
                    onChange={(e) => setSelectedTopic(e.target.value)}
                  >
                    <option>Polity</option>
                    <option>History</option>
                    <option>Economy</option>
                    <option>Geography</option>
                    <option>Environment</option>
                    <option>Science</option>
                  </select>
                </div>

                <div className="config-section">
                  <label className="config-label">Difficulty Level</label>
                  <div className="difficulty-buttons">
                    {['easy', 'medium', 'hard'].map((diff) => (
                      <button
                        key={diff}
                        className={`difficulty-btn ${selectedDifficulty === diff ? 'active' : ''}`}
                        onClick={() => setSelectedDifficulty(diff)}
                      >
                        {diff.charAt(0).toUpperCase() + diff.slice(1)}
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              <div className="start-info">
                <div className="info-item">
                  <span className="info-icon">❓</span>
                  <span className="info-text">10 questions</span>
                </div>
                <div className="info-item">
                  <span className="info-icon">⏱️</span>
                  <span className="info-text">5 minutes</span>
                </div>
                <div className="info-item">
                  <span className="info-icon">📊</span>
                  <span className="info-text">Negative marking: -0.67</span>
                </div>
              </div>

              <button
                className="btn-start"
                onClick={handleStartQuiz}
                disabled={loading}
              >
                {loading ? 'Generating Questions...' : 'Start Quiz'}
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (mode === 'quiz' && questions.length > 0) {
    const currentQuestion = questions[currentQuestionIndex];
    const questionNumber = currentQuestionIndex + 1;
    const isAnswered = selectedAnswers[currentQuestion.id] !== undefined;
    const minutes = Math.floor(timeRemaining / 60);
    const seconds = timeRemaining % 60;

    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="quiz-header">
              <div className="quiz-info">
                <h2 className="quiz-title">MCQ Quiz - Question {questionNumber}/10</h2>
                <div className="progress-bar">
                  <div className="progress-fill" style={{ width: `${(questionNumber / 10) * 100}%` }}></div>
                </div>
              </div>

              <div className={`timer ${timeRemaining < 60 ? 'warning' : ''}`}>
                ⏱️ {minutes}:{seconds.toString().padStart(2, '0')}
              </div>
            </div>

            <div className="quiz-container glass-panel">
              <div className="question-section">
                <h3 className="question-text">{currentQuestion.question_text}</h3>
                <p className="question-meta">
                  <span className="difficulty-badge">{currentQuestion.difficulty}</span>
                  <span className="topic-badge">{currentQuestion.topic_tag}</span>
                </p>

                <div className="options-container">
                  {[
                    { letter: 'A', text: currentQuestion.option_a },
                    { letter: 'B', text: currentQuestion.option_b },
                    { letter: 'C', text: currentQuestion.option_c },
                    { letter: 'D', text: currentQuestion.option_d },
                  ].map((option) => (
                    <button
                      key={option.letter}
                      className={`option-button ${
                        selectedAnswers[currentQuestion.id] === option.letter ? 'selected' : ''
                      }`}
                      onClick={() => handleSelectAnswer(option.letter)}
                    >
                      <span className="option-letter">{option.letter}</span>
                      <span className="option-text">{option.text}</span>
                    </button>
                  ))}
                </div>

                {currentQuestion.eliminator_hint && (
                  <div className="eliminator-hint">
                    <span className="hint-icon">💡</span>
                    <span className="hint-text">{currentQuestion.eliminator_hint}</span>
                  </div>
                )}
              </div>

              <div className="quiz-navigation">
                <button
                  className="nav-btn"
                  onClick={handlePreviousQuestion}
                  disabled={currentQuestionIndex === 0}
                >
                  ← Previous
                </button>

                <div className="question-counter">
                  {currentQuestionIndex + 1} / {questions.length}
                </div>

                {currentQuestionIndex < questions.length - 1 ? (
                  <button className="nav-btn" onClick={handleNextQuestion}>
                    Next →
                  </button>
                ) : (
                  <button
                    className="nav-btn submit"
                    onClick={handleSubmitQuiz}
                    disabled={loading}
                  >
                    {loading ? 'Submitting...' : 'Submit Quiz'}
                  </button>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (mode === 'results' && results.length > 0) {
    const { totalMarks, correctCount, accuracy } = calculateStats();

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

            <div className="results-header glass-panel">
              <div className="score-circle">
                <span className="score-value">{accuracy}%</span>
                <span className="score-label">Accuracy</span>
              </div>

              <div className="score-stats">
                <div className="stat-box">
                  <span className="stat-value">{correctCount}</span>
                  <span className="stat-label">Correct</span>
                </div>
                <div className="stat-box">
                  <span className="stat-value">{results.length - correctCount}</span>
                  <span className="stat-label">Incorrect</span>
                </div>
                <div className="stat-box">
                  <span className="stat-value">{totalMarks.toFixed(1)}</span>
                  <span className="stat-label">Marks</span>
                </div>
              </div>
            </div>

            <div className="results-container">
              <h3 className="results-title">Review Answers</h3>
              {results.map((result, idx) => (
                <div
                  key={idx}
                  className={`result-card glass-panel ${result.isCorrect ? 'correct' : 'incorrect'}`}
                >
                  <div className="result-header">
                    <span className="result-number">Q{idx + 1}</span>
                    <span className={`result-status ${result.isCorrect ? 'correct' : 'incorrect'}`}>
                      {result.isCorrect ? '✓' : '✗'}
                    </span>
                  </div>
                  <p className="result-explanation">{result.explanation}</p>
                </div>
              ))}
            </div>

            <div className="results-actions">
              <button className="btn-retry" onClick={() => setMode('start')}>
                Retry Quiz
              </button>
              <Link href="/dashboard" className="btn-dashboard">
                Back to Dashboard
              </Link>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return null;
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
