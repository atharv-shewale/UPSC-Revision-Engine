'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { revisionAPI, RevisionCard } from '@/lib/api-services';

interface RevisionStats {
  total_cards: number;
  cards_due_today: number;
  cards_reviewed_today: number;
  mastery_percentage: number;
}

export default function RevisionPage() {
  const router = useRouter();
  const [cards, setCards] = useState<RevisionCard[]>([]);
  const [stats, setStats] = useState<RevisionStats | null>(null);
  const [currentCardIdx, setCurrentCardIdx] = useState(0);
  const [isFlipped, setIsFlipped] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [reviewMode, setReviewMode] = useState<'due' | 'all' | 'topic'>('due');
  const [selectedTopic, setSelectedTopic] = useState('');
  const [topics, setTopics] = useState<string[]>([]);
  const [generating, setGenerating] = useState(false);
  const [reviewingCard, setReviewingCard] = useState(false);
  const [reviewTimer, setReviewTimer] = useState(0);

  useEffect(() => {
    fetchDueCards();
    fetchStats();
  }, []);

  useEffect(() => {
    if (reviewingCard && isFlipped) {
      const timer = setInterval(() => {
        setReviewTimer((prev) => prev + 1);
      }, 1000);
      return () => clearInterval(timer);
    }
  }, [reviewingCard, isFlipped]);

  const fetchDueCards = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await revisionAPI.getCardsDue(50);
      setCards(data || []);
      const uniqueTopics = Array.from(new Set((data || []).map((c: RevisionCard) => c.topic)));
      setTopics(uniqueTopics);
    } catch (err) {
      console.error('Error fetching due cards:', err);
      setError('Failed to load flashcards. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      const data = await revisionAPI.getStats();
      setStats(data);
    } catch (err) {
      console.error('Error fetching stats:', err);
    }
  };

  const handleReview = async (quality: number) => {
    if (!currentCard) return;

    try {
      setReviewingCard(true);
      await revisionAPI.updateCard(currentCard.id, quality, reviewTimer);
      
      // Move to next card
      const nextIdx = currentCardIdx + 1;
      if (nextIdx < cards.length) {
        setCurrentCardIdx(nextIdx);
        setIsFlipped(false);
        setReviewTimer(0);
      } else {
        // Review complete
        alert('Review session complete!');
        setCurrentCardIdx(0);
        setIsFlipped(false);
        setReviewTimer(0);
        fetchDueCards(); // Refresh cards
      }
    } catch (err) {
      console.error('Error reviewing card:', err);
      setError('Failed to save review. Please try again.');
    } finally {
      setReviewingCard(false);
    }
  };

  const handleGenerateCards = async () => {
    if (!selectedTopic) {
      alert('Please select a topic');
      return;
    }

    try {
      setGenerating(true);
      // TODO: Implement card generation via API when endpoint is available
      alert('Card generation will be available soon');
    } catch (err) {
      alert('Failed to generate cards');
      console.error(err);
    } finally {
      setGenerating(false);
    }
  };

  if (loading) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="loading-state">Loading flashcards...</div>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="error-state" style={{ padding: '20px', color: '#ff6b6b', textAlign: 'center' }}>
              {error}
              <br />
              <button 
                onClick={fetchDueCards}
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

  const currentCard = cards[currentCardIdx];
  const progress = currentCardIdx + 1;
  const total = cards.length;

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
            <h1 className="page-title">🎴 Flashcard Revision</h1>
            <div className="header-stats">
              <div className="stat-badge">
                <span>{progress} / {total}</span>
              </div>
            </div>
          </div>

          {/* Stats Overview */}
          {stats && (
            <div className="stats-overview glass-panel">
              <div className="stat-item">
                <span className="stat-icon">📚</span>
                <span className="stat-text">{stats.total_cards} Total Cards</span>
              </div>
              <div className="stat-item">
                <span className="stat-icon">📋</span>
                <span className="stat-text">{stats.cards_due_today} Due Today</span>
              </div>
              <div className="stat-item">
                <span className="stat-icon">✅</span>
                <span className="stat-text">{stats.cards_reviewed_today} Reviewed Today</span>
              </div>
              <div className="stat-item">
                <span className="stat-icon">🎯</span>
                <span className="stat-text">{stats.mastery_percentage}% Mastery</span>
              </div>
            </div>
          )}

          {/* Main Content Grid */}
          <div className="revision-grid">
            {/* Card Flipper */}
            <div className="card-section glass-panel">
              <div className="progress-section">
                <div className="progress-info">
                  <span className="progress-label">Progress</span>
                  <span className="progress-value">{progress} / {total}</span>
                </div>
                <div className="progress-bar">
                  <div className="progress-fill" style={{ width: `${(progress / total) * 100}%` }}></div>
                </div>
              </div>

              {currentCard ? (
                <>
                  <div
                    className={`flip-card ${isFlipped ? 'flipped' : ''}`}
                    onClick={() => setIsFlipped(!isFlipped)}
                  >
                    <div className="flip-card-inner">
                      <div className="flip-card-front">
                        <div className="card-content">
                          <div className="card-badge">{currentCard.topic}</div>
                          <p className="card-text">{currentCard.front}</p>
                          <p className="card-hint">Click to reveal answer</p>
                        </div>
                      </div>
                      <div className="flip-card-back">
                        <div className="card-content">
                          <p className="card-text">{currentCard.back}</p>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* SM-2 Rating Buttons */}
                  {isFlipped && (
                    <div className="rating-section">
                      <p className="rating-label">How well did you remember?</p>
                      <div className="rating-buttons">
                        <button
                          className="rating-btn rating-1"
                          onClick={() => handleReview(0)}
                          title="I forgot the answer"
                        >
                          <span className="rating-emoji">😭</span>
                          <span className="rating-text">Again</span>
                        </button>
                        <button
                          className="rating-btn rating-2"
                          onClick={() => handleReview(1)}
                          title="Difficult to remember"
                        >
                          <span className="rating-emoji">😕</span>
                          <span className="rating-text">Hard</span>
                        </button>
                        <button
                          className="rating-btn rating-3"
                          onClick={() => handleReview(2)}
                          title="Barely remembered"
                        >
                          <span className="rating-emoji">😐</span>
                          <span className="rating-text">OK</span>
                        </button>
                        <button
                          className="rating-btn rating-4"
                          onClick={() => handleReview(3)}
                          title="Good, but took time"
                        >
                          <span className="rating-emoji">🙂</span>
                          <span className="rating-text">Good</span>
                        </button>
                        <button
                          className="rating-btn rating-5"
                          onClick={() => handleReview(4)}
                          title="Perfect! Instant recall"
                        >
                          <span className="rating-emoji">🎉</span>
                          <span className="rating-text">Perfect</span>
                        </button>
                      </div>
                    </div>
                  )}

                  {/* Navigation */}
                  <div className="card-navigation">
                    <button
                      className="nav-btn"
                      onClick={() => setCurrentCardIdx(Math.max(0, currentCardIdx - 1))}
                      disabled={currentCardIdx === 0}
                    >
                      ← Previous
                    </button>
                    <button
                      className="nav-btn"
                      onClick={() => setCurrentCardIdx(Math.min(cards.length - 1, currentCardIdx + 1))}
                      disabled={currentCardIdx === cards.length - 1}
                    >
                      Next →
                    </button>
                  </div>
                </>
              ) : (
                <div className="empty-state">
                  <p>No cards to review</p>
                </div>
              )}
            </div>

            {/* Sidebar */}
            <div className="card-sidebar glass-panel">
              <h3 className="sidebar-title">Generate New Cards</h3>

              <div className="topic-selector">
                <label className="label">Select Topic:</label>
                <select
                  value={selectedTopic}
                  onChange={(e) => setSelectedTopic(e.target.value)}
                  className="select-input"
                >
                  <option value="">Choose a topic...</option>
                  {topics.map((topic) => (
                    <option key={topic} value={topic}>
                      {topic}
                    </option>
                  ))}
                  <option value="custom">Custom Topic...</option>
                </select>
              </div>

              <button
                className="btn-primary-full"
                onClick={handleGenerateCards}
                disabled={generating}
              >
                {generating ? 'Generating...' : 'Generate Cards'}
              </button>

              <hr className="divider" />

              <h3 className="sidebar-title">Filter by Topic</h3>
              <div className="topic-list">
                {topics.map((topic) => (
                  <button
                    key={topic}
                    className="topic-filter-btn"
                    onClick={() => {
                      // Filter implementation
                    }}
                  >
                    {topic}
                  </button>
                ))}
              </div>

              <hr className="divider" />

              <div className="card-stats">
                <h3 className="sidebar-title">Card Statistics</h3>
                <div className="stat-detail">
                  <span className="label">Ease Factor:</span>
                  <span className="value">{currentCard?.ease_factor.toFixed(2) || 'N/A'}</span>
                </div>
                <div className="stat-detail">
                  <span className="label">Interval:</span>
                  <span className="value">{currentCard?.interval_days || 0} days</span>
                </div>
                <div className="stat-detail">
                  <span className="label">Repetitions:</span>
                  <span className="value">{currentCard?.repetitions || 0}</span>
                </div>
              </div>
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
        <Link href="/revision" className="nav-item active">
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
