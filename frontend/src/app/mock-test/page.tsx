'use client';

import { mockTestAPI, MockTest, MockTestQuestion, MockTestResult } from '@/lib/api-services';

interface QuestionStatus {
  [key: number]: 'attempted' | 'unattempted' | 'flagged';
}

interface UserAnswers {
  [key: number]: string | null; // A/B/C/D or null
}

export default function MockTestPage() {
  const [mode, setMode] = useState<'browse' | 'start' | 'exam' | 'results'>('browse');
  const [tests, setTests] = useState<MockTest[]>([]);
  const [selectedTest, setSelectedTest] = useState<MockTest | null>(null);
  const [currentTestId, setCurrentTestId] = useState<number | null>(null);
  const [currentAttemptId, setCurrentAttemptId] = useState<number | null>(null);
  const [questions, setQuestions] = useState<MockTestQuestion[]>([]);
  const [currentQIdx, setCurrentQIdx] = useState(0);
  const [timeLeft, setTimeLeft] = useState(0);
  const [timerActive, setTimerActive] = useState(false);
  const [answers, setAnswers] = useState<UserAnswers>({});
  const [questionStatus, setQuestionStatus] = useState<QuestionStatus>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showPalette, setShowPalette] = useState(true);
  const [selectedSection, setSelectedSection] = useState('all');
  const [testResults, setTestResults] = useState<MockTestResult | null>(null);

  useEffect(() => {
    fetchTests();
  }, []);

  useEffect(() => {
    if (!timerActive || mode !== 'exam') return;

    const timer = setInterval(() => {
      setTimeLeft(prev => {
        if (prev <= 1) {
          submitExam();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(timer);
  }, [timerActive, mode]);

  const fetchTests = async () => {
    try {
      setLoading(true);
      setError('');
      const data = await mockTestAPI.listTests(undefined, 50, 0);
      setTests(data || []);
    } catch (err) {
      console.error('Error fetching tests:', err);
      setError('Failed to load mock tests. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleSelectTest = (test: MockTest) => {
    setSelectedTest(test);
    setMode('start');
  };

  const startTest = async (testId: number) => {
    try {
      setLoading(true);
      setError('');

      // Start test attempt
      const attemptData = await mockTestAPI.startTest(testId);
      setCurrentAttemptId(attemptData.attempt_id);
      setCurrentTestId(testId);

      // Fetch test details with questions
      const testData = await mockTestAPI.getTest(testId);
      if (!testData.questions) {
        throw new Error('No questions found');
      }

      const qs = testData.questions as MockTestQuestion[];
      setQuestions(qs);
      setTimeLeft((testData.duration_minutes || 120) * 60);
      setCurrentQIdx(0);
      setAnswers({});
      setQuestionStatus(qs.reduce((acc, q) => ({ ...acc, [q.id]: 'unattempted' }), {}));
      setMode('exam');
      setTimerActive(true);
    } catch (err) {
      console.error('Error starting test:', err);
      setError('Failed to start test. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleSelectAnswer = (optionLetter: string) => {
    if (currentQIdx >= 0 && currentQIdx < questions.length) {
      const qId = questions[currentQIdx].id;
      setAnswers({ ...answers, [qId]: optionLetter });
      setQuestionStatus({ ...questionStatus, [qId]: 'attempted' });
    }
  };

  const toggleFlag = () => {
    if (currentQIdx >= 0 && currentQIdx < questions.length) {
      const qId = questions[currentQIdx].id;
      const currentStatus = questionStatus[qId] || 'unattempted';
      const newStatus = currentStatus === 'flagged' ? 'attempted' : 'flagged';
      setQuestionStatus({ ...questionStatus, [qId]: newStatus });
    }
  };

  const goToQuestion = (idx: number) => {
    setCurrentQIdx(idx);
  };

  const nextQuestion = () => {
    if (currentQIdx < questions.length - 1) {
      setCurrentQIdx(currentQIdx + 1);
    }
  };

  const prevQuestion = () => {
    if (currentQIdx > 0) {
      setCurrentQIdx(currentQIdx - 1);
    }
  };

  const submitExam = async () => {
    if (!currentTestId) return;

    try {
      setTimerActive(false);
      setLoading(true);

      const answersList = questions.map(q => ({
        question_id: q.id,
        selected_option: answers[q.id] || null,
      }));

      const results = await mockTestAPI.submitTest(currentTestId, answersList);
      setTestResults(results);
      setMode('results');
    } catch (err) {
      console.error('Error submitting exam:', err);
      setError('Failed to submit exam. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const formatTime = (seconds: number) => {
    const hours = Math.floor(seconds / 3600);
    const mins = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    return `${hours.toString().padStart(2, '0')}:${mins.toString().padStart(2, '0')}:${secs
      .toString()
      .padStart(2, '0')}`;
  };

  const currentQuestion = questions[currentQIdx];
  const sections = [...new Set(questions.map(q => q.section))];
  const filteredQuestions = selectedSection === 'all' ? questions : questions.filter(q => q.section === selectedSection);

  if (loading && mode === 'browse') {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="loading-state">Loading Mock Tests...</div>
          </div>
        </div>
      </div>
    );
  }

  if (mode === 'browse') {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="page-header">
              <Link href="/dashboard" className="back-link">
                ← Dashboard
              </Link>
              <h1 className="page-title">🧪 Mock Test Exams</h1>
            </div>

            {error && <div className="error-message">{error}</div>}

            <div className="mock-browse-grid">
              {tests.length > 0 ? (
                tests.map(test => (
                  <div key={test.id} className="mock-test-card glass-panel">
                    <h3 className="test-card-title">{test.title}</h3>
                    <p className="test-card-desc">{test.description}</p>
                    <div className="test-card-meta">
                      <span className="meta-item">📋 {test.total_questions} Questions</span>
                      <span className="meta-item">⏱️ {test.duration_minutes} mins</span>
                      <span className="meta-item">⭐ {test.total_marks} marks</span>
                      <span className="meta-item">📊 {test.difficulty}</span>
                    </div>
                    <button
                      className="btn-start-test"
                      onClick={() => handleSelectTest(test)}
                    >
                      Start Test
                    </button>
                  </div>
                ))
              ) : (
                <p className="no-tests">No mock tests available. Check back later!</p>
              )}
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (mode === 'start' && selectedTest) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="page-header">
              <button className="back-link" onClick={() => { setMode('browse'); setSelectedTest(null); }}>
                ← Back to Tests
              </button>
              <h1 className="page-title">🧪 Mock Test Exam</h1>
            </div>

            <div className="mock-start-screen glass-panel">
              <div className="start-content">
                <h2 className="start-title">{selectedTest.title}</h2>
                <p className="start-description">{selectedTest.description}</p>

                <div className="test-details-grid">
                  <div className="detail-box">
                    <span className="detail-label">Total Questions</span>
                    <span className="detail-value">{selectedTest.total_questions}</span>
                  </div>
                  <div className="detail-box">
                    <span className="detail-label">Duration</span>
                    <span className="detail-value">{selectedTest.duration_minutes} mins</span>
                  </div>
                  <div className="detail-box">
                    <span className="detail-label">Total Marks</span>
                    <span className="detail-value">{selectedTest.total_marks}</span>
                  </div>
                  <div className="detail-box">
                    <span className="detail-label">Difficulty</span>
                    <span className="detail-value">{selectedTest.difficulty}</span>
                  </div>
                </div>

                <div className="instructions-box glass-panel">
                  <h4 className="instructions-title">📌 Exam Instructions</h4>
                  <ul className="instructions-list">
                    <li>Each question carries {selectedTest.total_marks / selectedTest.total_questions} marks</li>
                    <li>Negative marking: 0.67 marks per wrong answer</li>
                    <li>Flag questions to review later</li>
                    <li>Timer cannot be paused once started</li>
                    <li>Results available immediately after submission</li>
                    <li>You can review your answers before submitting</li>
                  </ul>
                </div>

                <div className="start-actions">
                  <button
                    className="btn-start-now"
                    onClick={() => startTest(selectedTest.id)}
                    disabled={loading}
                  >
                    {loading ? 'Loading...' : 'Start Test Now'}
                  </button>
                  <button
                    className="btn-back"
                    onClick={() => { setMode('browse'); setSelectedTest(null); }}
                  >
                    Cancel
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (mode === 'results' && testResults) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="page-header">
              <Link href="/dashboard" className="back-link">
                ← Dashboard
              </Link>
              <h1 className="page-title">📊 Exam Results</h1>
            </div>

            <div className="results-screen-full glass-panel">
              <div className="results-header">
                <h2 className="results-title">{testResults.title} - Results</h2>
              </div>

              <div className="score-section">
                <div className="score-card large">
                  <span className="score-label">Total Score</span>
                  <span className="score-value">{testResults.marks_obtained.toFixed(2)}</span>
                  <span className="score-max">/ {testResults.total_marks}</span>
                </div>

                <div className="score-stats">
                  <div className="stat-box">
                    <span className="stat-label">Correct</span>
                    <span className="stat-value">{testResults.questions_correct}</span>
                  </div>
                  <div className="stat-box">
                    <span className="stat-label">Incorrect</span>
                    <span className="stat-value">{testResults.questions_attempted - testResults.questions_correct}</span>
                  </div>
                  <div className="stat-box">
                    <span className="stat-label">Unattempted</span>
                    <span className="stat-value">{testResults.questions_attempted}</span>
                  </div>
                  <div className="stat-box">
                    <span className="stat-label">Accuracy</span>
                    <span className="stat-value">{testResults.accuracy_percentage.toFixed(1)}%</span>
                  </div>
                </div>
              </div>

              <div className="results-actions">
                <button
                  className="btn-review"
                  onClick={() => { setMode('browse'); setSelectedTest(null); setTestResults(null); }}
                >
                  Take Another Test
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

  // Exam Mode
  return (
    <div className="exam-container">
      {/* Header */}
      <div className="exam-header glass-panel">
        <div className="header-left">
          <h2 className="exam-title">{selectedTest?.title}</h2>
          <button className="btn-palette" onClick={() => setShowPalette(!showPalette)}>
            {showPalette ? '🗂️ Hide' : '🗂️ Show'} Palette
          </button>
        </div>

        <div className="header-center">
          <span className="question-counter">
            Question {currentQIdx + 1} of {questions.length}
          </span>
        </div>

          <div className="header-right">
            <div className={`timer ${timeLeft <= 600 ? 'warning' : ''}`}>
              <span className="timer-label">Time Left</span>
              <span className="timer-value">{formatTime(timeLeft)}</span>
            </div>
            <button className="btn-submit" onClick={submitExam} disabled={loading}>
              {loading ? 'Submitting...' : 'Submit Exam'}
            </button>
          </div>
      </div>

      <div className="exam-body">
        {/* Question Palette - Left */}
        {showPalette && (
          <div className="question-palette glass-panel">
            <div className="palette-header">
              <h3 className="palette-title">Questions</h3>
            </div>

            <div className="section-tabs">
              <button
                className={`tab ${selectedSection === 'all' ? 'active' : ''}`}
                onClick={() => setSelectedSection('all')}
              >
                All ({questions.length})
              </button>
              {sections.map((section) => (
                <button
                  key={section}
                  className={`tab ${selectedSection === section ? 'active' : ''}`}
                  onClick={() => setSelectedSection(section)}
                >
                  {section}
                </button>
              ))}
            </div>

            <div className="palette-questions">
              {filteredQuestions.map((q, idx) => (
                <button
                  key={q.id}
                  className={`palette-item ${currentQIdx === questions.indexOf(q) ? 'current' : ''} ${
                    questionStatus[q.id]
                  }`}
                  onClick={() => goToQuestion(questions.indexOf(q))}
                >
                  <span className="item-num">{questions.indexOf(q) + 1}</span>
                  <span className="item-status">
                    {questionStatus[q.id] === 'attempted' && '●'}
                    {questionStatus[q.id] === 'unattempted' && '○'}
                    {questionStatus[q.id] === 'flagged' && '⚑'}
                  </span>
                </button>
              ))}
            </div>

            <div className="palette-legend">
              <div className="legend-item">
                <span className="legend-dot attempted">●</span>
                <span>Attempted</span>
              </div>
              <div className="legend-item">
                <span className="legend-dot unattempted">○</span>
                <span>Unattempted</span>
              </div>
              <div className="legend-item">
                <span className="legend-dot flagged">⚑</span>
                <span>Flagged</span>
              </div>
            </div>
          </div>
        )}

        {/* Question Display - Main */}
        <div className="question-main">
          <div className="question-box glass-panel">
            <h2 className="question-text">{currentQuestion?.question_text}</h2>

            <div className="options">
              {['A', 'B', 'C', 'D'].map((letter, idx) => {
                const optionKey = `option_${letter.toLowerCase()}` as keyof MockTestQuestion;
                const optionText = currentQuestion?.[optionKey] as string | undefined;
                return (
                  <button
                    key={letter}
                    className={`option ${answers[currentQuestion?.id || -1] === letter ? 'selected' : ''}`}
                    onClick={() => handleSelectAnswer(letter)}
                  >
                    <span className="option-letter">{letter}</span>
                    <span className="option-text">{optionText}</span>
                  </button>
                );
              })}
            </div>
          </div>

          <div className="question-controls glass-panel">
            <button className="btn-flag" onClick={toggleFlag}>
              {questionStatus[currentQuestion?.id || -1] === 'flagged' ? '🚩 Unflag' : '🚩 Flag'}
            </button>

            <div className="nav-buttons">
              <button className="btn-nav" onClick={prevQuestion} disabled={currentQIdx === 0}>
                ← Previous
              </button>
              <button className="btn-nav" onClick={nextQuestion} disabled={currentQIdx === questions.length - 1}>
                Next →
              </button>
            </div>

            <button className="btn-submit-main" onClick={submitExam} disabled={loading}>
              {loading ? 'Submitting...' : 'Submit & View Results'}
            </button>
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
        <Link href="/answer-writing" className="nav-item">
          <span className="nav-icon">✍️</span>
          <span className="nav-label">Mains Answer</span>
        </Link>
        <Link href="/current-affairs" className="nav-item">
          <span className="nav-icon">📰</span>
          <span className="nav-label">Current Affairs</span>
        </Link>
        <Link href="/mock-test" className="nav-item active">
          <span className="nav-icon">🧪</span>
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
