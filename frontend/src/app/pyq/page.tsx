'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { pyqAPI, PYQQuestion } from '@/lib/api-services';

interface EvaluationResult {
  score: number;
  structure_score: number;
  content_score: number;
  keyword_coverage: number;
  missing_keywords: string[];
  band: string;
  dimension_coverage: Record<string, boolean>;
}

interface TrendData {
  topic: string;
  frequency: number;
  year_appearances: Record<number, number>;
  likely_repeat: boolean;
}

export default function PYQPage() {
  const [pyqs, setPyqs] = useState<PYQQuestion[]>([]);
  const [filteredPyqs, setFilteredPyqs] = useState<PYQQuestion[]>([]);
  const [selectedPyq, setSelectedPyq] = useState<PYQQuestion | null>(null);
  const [userAnswer, setUserAnswer] = useState('');
  const [evaluation, setEvaluation] = useState<EvaluationResult | null>(null);
  const [trends, setTrends] = useState<TrendData[]>([]);
  const [loading, setLoading] = useState(true);
  const [evaluating, setEvaluating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Filter states
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedTopic, setSelectedTopic] = useState('');
  const [selectedPaper, setSelectedPaper] = useState('');
  const [selectedYear, setSelectedYear] = useState('');
  const [selectedDifficulty, setSelectedDifficulty] = useState('');

  // Mock data for dropdowns (topics, papers, years, difficulties)
  const topics = ['Polity', 'History', 'Economy', 'Geography', 'Science', 'Current Affairs'];
  const papers = ['GS1', 'GS2', 'GS3', 'GS4'];
  const years = ['2023', '2022', '2021', '2020', '2019', '2018', '2017', '2016', '2015'];
  const difficulties = ['1', '2', '3', '4', '5'];

  useEffect(() => {
    fetchPyqs();
  }, []);

  useEffect(() => {
    applyFilters();
  }, [pyqs, searchTerm, selectedTopic, selectedPaper, selectedYear, selectedDifficulty]);

  const fetchPyqs = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await pyqAPI.getQuestions(
        selectedPaper || undefined,
        selectedDifficulty ? parseInt(selectedDifficulty) : undefined,
        selectedYear ? parseInt(selectedYear) : undefined
      );
      setPyqs(data || []);
      if ((data || []).length > 0) {
        setSelectedPyq(data[0]);
      }
    } catch (err) {
      console.error('Error fetching PYQs:', err);
      setError('Failed to load PYQs. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const fetchTrends = async () => {
    try {
      // TODO: Implement trends fetching when API endpoint becomes available
      const mockTrends: TrendData[] = [
        {
          topic: 'Polity',
          frequency: 15,
          year_appearances: { 2023: 3, 2022: 2, 2021: 2 },
          likely_repeat: true,
        },
        {
          topic: 'History',
          frequency: 12,
          year_appearances: { 2023: 2, 2022: 3, 2021: 1 },
          likely_repeat: true,
        },
        {
          topic: 'Economy',
          frequency: 10,
          year_appearances: { 2023: 2, 2022: 2, 2021: 1 },
          likely_repeat: false,
        },
      ];
      setTrends(mockTrends);
    } catch (err) {
      console.error('Error fetching trends:', err);
    }
  };

  const applyFilters = () => {
    let results = pyqs;

    if (searchTerm) {
      results = results.filter(
        (p) =>
          p.question_text.toLowerCase().includes(searchTerm.toLowerCase()) ||
          p.topic_tags.some((t) => t.toLowerCase().includes(searchTerm.toLowerCase()))
      );
    }

    if (selectedTopic) {
      results = results.filter((p) => p.topic_tags.includes(selectedTopic));
    }

    if (selectedPaper) {
      results = results.filter((p) => p.paper === selectedPaper);
    }

    if (selectedYear) {
      results = results.filter((p) => p.year.toString() === selectedYear);
    }

    if (selectedDifficulty) {
      results = results.filter((p) => p.difficulty.toString() === selectedDifficulty);
    }

    setFilteredPyqs(results);
    if (results.length > 0 && !results.includes(selectedPyq!)) {
      setSelectedPyq(results[0]);
    }
  };

  const handleEvaluateAnswer = async () => {
    if (!selectedPyq || !userAnswer.trim()) {
      alert('Please select a question and write an answer');
      return;
    }

    try {
      setEvaluating(true);
      setError(null);
      const result = await pyqAPI.submitAttempt(selectedPyq.id, userAnswer);
      setEvaluation(result);
    } catch (err) {
      console.error('Error evaluating answer:', err);
      setError('Failed to evaluate answer. Please try again.');
    } finally {
      setEvaluating(false);
    }
  };

  const clearFilters = () => {
    setSearchTerm('');
    setSelectedTopic('');
    setSelectedPaper('');
    setSelectedYear('');
    setSelectedDifficulty('');
  };

  const wordCount = userAnswer.trim().split(/\s+/).length;
  const charCount = userAnswer.length;

  if (loading) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="loading-state">Loading PYQs...</div>
          </div>
        </div>
      </div>
    );
  }

  if (error && !selectedPyq) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="error-state" style={{ padding: '20px', color: '#ff6b6b', textAlign: 'center' }}>
              {error}
              <br />
              <button 
                onClick={fetchPyqs}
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

  return (
    <div className="dashboard-wrapper">
      <div className="dashboard-container">
        <Sidebar />
        <div className="main-content">
          {/* Header */}
          <div className="page-header">
            <Link href="/dashboard" className="back-link">
              ← Dashboard
            </Link>
            <h1 className="page-title">📝 Past Year Questions</h1>
            <div className="header-stats">
              <div className="stat-badge">{filteredPyqs.length} Questions</div>
            </div>
          </div>

          {/* Main PYQ Grid */}
          <div className="pyq-grid">
            {/* Left Panel - Questions */}
            <div className="pyq-browser glass-panel">
              <div className="browser-header">
                <h3 className="browser-title">Questions</h3>
                <button className="filter-toggle-btn" onClick={clearFilters}>
                  ✕ Clear
                </button>
              </div>

              {/* Search */}
              <div className="search-box">
                <input
                  type="text"
                  placeholder="Search questions..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="search-input"
                />
              </div>

              {/* Filters */}
              <div className="filters-section">
                <div className="filter-group">
                  <label className="filter-label">Topic</label>
                  <select
                    value={selectedTopic}
                    onChange={(e) => setSelectedTopic(e.target.value)}
                    className="filter-select"
                  >
                    <option value="">All Topics</option>
                    {topics.map((t) => (
                      <option key={t} value={t}>
                        {t}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="filter-group">
                  <label className="filter-label">Paper</label>
                  <select
                    value={selectedPaper}
                    onChange={(e) => setSelectedPaper(e.target.value)}
                    className="filter-select"
                  >
                    <option value="">All Papers</option>
                    {papers.map((p) => (
                      <option key={p} value={p}>
                        {p}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="filter-group">
                  <label className="filter-label">Year</label>
                  <select
                    value={selectedYear}
                    onChange={(e) => setSelectedYear(e.target.value)}
                    className="filter-select"
                  >
                    <option value="">All Years</option>
                    {years.map((y) => (
                      <option key={y} value={y}>
                        {y}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="filter-group">
                  <label className="filter-label">Difficulty</label>
                  <select
                    value={selectedDifficulty}
                    onChange={(e) => setSelectedDifficulty(e.target.value)}
                    className="filter-select"
                  >
                    <option value="">All Levels</option>
                    {difficulties.map((d) => (
                      <option key={d} value={d}>
                        ⭐ {d}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              {/* Questions List */}
              <div className="questions-list">
                {filteredPyqs.length > 0 ? (
                  filteredPyqs.map((pyq) => (
                    <button
                      key={pyq.id}
                      className={`question-item ${selectedPyq?.id === pyq.id ? 'active' : ''}`}
                      onClick={() => {
                        setSelectedPyq(pyq);
                        setUserAnswer('');
                        setEvaluation(null);
                      }}
                    >
                      <div className="question-meta">
                        <span className="question-year">{pyq.year}</span>
                        <span className="question-paper">{pyq.paper}</span>
                        <span className="question-difficulty">{'⭐'.repeat(pyq.difficulty)}</span>
                      </div>
                      <p className="question-text">{pyq.question_text.substring(0, 80)}...</p>
                      <div className="question-tags">
                        {pyq.topic_tags.slice(0, 2).map((tag) => (
                          <span key={tag} className="tag">
                            {tag}
                          </span>
                        ))}
                      </div>
                    </button>
                  ))
                ) : (
                  <div className="no-results">No questions found</div>
                )}
              </div>
            </div>

            {/* Right Panel - Answer & Evaluation */}
            <div className="pyq-workspace">
              {selectedPyq ? (
                <>
                  {/* Question Display */}
                  <div className="question-display glass-panel">
                    <div className="question-header">
                      <div className="question-meta-full">
                        <span className="meta-item">📅 {selectedPyq.year}</span>
                        <span className="meta-item">📄 {selectedPyq.paper}</span>
                        <span className="meta-item">⭐ Level {selectedPyq.difficulty}</span>
                        <span className="meta-item">📊 Asked {selectedPyq.times_appeared}x</span>
                      </div>
                    </div>

                    <div className="question-content">
                      <p className="question-full">{selectedPyq.question_text}</p>
                    </div>

                    <div className="hint-box">
                      <strong>💡 Hint:</strong> {selectedPyq.answer_hint}
                    </div>
                  </div>

                  {/* Answer Writing Area */}
                  <div className="answer-section glass-panel">
                    <div className="answer-header">
                      <h3 className="answer-title">Your Answer</h3>
                      <div className="word-counter">
                        {wordCount} words • {charCount} chars
                      </div>
                    </div>

                    <textarea
                      value={userAnswer}
                      onChange={(e) => setUserAnswer(e.target.value)}
                      placeholder="Write your answer here. Aim for 250-300 words for Mains style questions..."
                      className="answer-textarea"
                    />

                    <div className="answer-actions">
                      <button
                        className="btn-evaluate"
                        onClick={handleEvaluateAnswer}
                        disabled={evaluating || !userAnswer.trim()}
                      >
                        {evaluating ? '⏳ Evaluating...' : '📊 Evaluate Answer'}
                      </button>
                    </div>
                  </div>

                  {/* Evaluation Results */}
                  {evaluation && (
                    <div className="evaluation-panel glass-panel">
                      <h3 className="eval-title">📈 AI Evaluation</h3>

                      <div className="eval-scores">
                        <div className="score-card">
                          <div className="score-value">{evaluation.score}/10</div>
                          <div className="score-label">Overall Score</div>
                          <div className="score-band">{evaluation.band}</div>
                        </div>

                        <div className="score-card">
                          <div className="score-value">{evaluation.structure_score}/10</div>
                          <div className="score-label">Structure</div>
                        </div>

                        <div className="score-card">
                          <div className="score-value">{evaluation.content_score}/10</div>
                          <div className="score-label">Content Quality</div>
                        </div>

                        <div className="score-card">
                          <div className="score-value">{evaluation.keyword_coverage}%</div>
                          <div className="score-label">Keywords</div>
                        </div>
                      </div>

                      <div className="eval-details">
                        <h4 className="eval-subtitle">Dimension Coverage</h4>
                        <div className="dimensions-grid">
                          {Object.entries(evaluation.dimension_coverage).map(([key, covered]) => (
                            <div key={key} className={`dimension ${covered ? 'covered' : 'missed'}`}>
                              <span>{covered ? '✓' : '✗'}</span>
                              <span>{key.replace(/_/g, ' ')}</span>
                            </div>
                          ))}
                        </div>
                      </div>

                      {evaluation.missing_keywords.length > 0 && (
                        <div className="missing-keywords">
                          <h4 className="eval-subtitle">📌 Missing Keywords</h4>
                          <div className="keywords-list">
                            {evaluation.missing_keywords.map((kw, idx) => (
                              <span key={idx} className="keyword-badge">
                                {kw}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                </>
              ) : (
                <div className="empty-state">
                  <p>Select a question to start answering</p>
                </div>
              )}
            </div>
          </div>

          {/* Trends Section */}
          <div className="trends-section glass-panel">
            <h3 className="trends-title">📊 Topic Trends & Patterns</h3>
            <div className="trends-grid">
              {trends.map((trend) => (
                <div key={trend.topic} className="trend-card">
                  <div className="trend-header">
                    <h4 className="trend-topic">{trend.topic}</h4>
                    <span className={`repeat-badge ${trend.likely_repeat ? 'likely' : 'unlikely'}`}>
                      {trend.likely_repeat ? '🔥 Likely' : '❄️ Unlikely'}
                    </span>
                  </div>

                  <div className="trend-freq">
                    <span className="freq-label">Frequency:</span>
                    <span className="freq-value">{trend.frequency} times</span>
                  </div>

                  <div className="trend-years">
                    <span className="years-label">Appearances:</span>
                    <div className="year-bars">
                      {Object.entries(trend.year_appearances)
                        .sort(([a], [b]) => parseInt(b) - parseInt(a))
                        .map(([year, count]) => (
                          <div key={year} className="year-bar" title={`${year}: ${count} times`}>
                            <div
                              className="bar-fill"
                              style={{ height: `${(count / 3) * 100}%` }}
                            ></div>
                            <div className="bar-label">{year}</div>
                          </div>
                        ))}
                    </div>
                  </div>
                </div>
              ))}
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
        <Link href="/pyq" className="nav-item active">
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
