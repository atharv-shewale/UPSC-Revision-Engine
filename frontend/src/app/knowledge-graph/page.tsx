'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { knowledgeGraphAPI, KnowledgeTopic, UserTopicProgress } from '@/lib/api-services';

export default function KnowledgeGraphPage() {
  const [topics, setTopics] = useState<KnowledgeTopic[]>([]);
  const [selectedTopic, setSelectedTopic] = useState<KnowledgeTopic | null>(null);
  const [selectedTopicProgress, setSelectedTopicProgress] = useState<UserTopicProgress | null>(null);
  const [relatedTopics, setRelatedTopics] = useState<KnowledgeTopic[]>([]);
  const [filterCategory, setFilterCategory] = useState('');
  const [searchTerm, setSearchTerm] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchTopics();
  }, []);

  useEffect(() => {
    if (selectedTopic) {
      fetchTopicDetails(selectedTopic.id);
    }
  }, [selectedTopic]);

  const fetchTopics = async () => {
    try {
      setLoading(true);
      setError('');
      const data = await knowledgeGraphAPI.listTopics(filterCategory || undefined, false, 100, 0);
      setTopics(data || []);
      if (data && data.length > 0) {
        setSelectedTopic(data[0]);
      }
    } catch (err) {
      console.error('Error fetching topics:', err);
      setError('Failed to load knowledge topics. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const fetchTopicDetails = async (topicId: number) => {
    try {
      const [progressData, relatedData] = await Promise.all([
        knowledgeGraphAPI.getTopicProgress(topicId),
        knowledgeGraphAPI.getRelatedTopics(topicId),
      ]);
      setSelectedTopicProgress(progressData);
      setRelatedTopics(relatedData || []);
    } catch (err) {
      console.error('Error fetching topic details:', err);
    }
  };

  const categories = ['', ...new Set(topics.map(t => t.category))];
  const filteredTopics = topics.filter(t => {
    const matchesCategory = !filterCategory || t.category === filterCategory;
    const matchesSearch = t.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         t.description.toLowerCase().includes(searchTerm.toLowerCase());
    return matchesCategory && matchesSearch;
  });

  if (loading) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="loading-state">Loading Knowledge Graph...</div>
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
                onClick={fetchTopics}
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
          <div className="page-header">
            <Link href="/dashboard" className="back-link">
              ← Dashboard
            </Link>
            <h1 className="page-title">🧠 Knowledge Graph</h1>
          </div>

          <div className="graph-grid">
            {/* Left Panel - Topics List */}
            <div className="graph-topics glass-panel">
              <div className="topics-header">
                <h3 className="topics-title">Topics</h3>
                <span className="topics-count">{filteredTopics.length}</span>
              </div>

              <div className="search-box graph-search">
                <input
                  type="text"
                  className="search-input"
                  placeholder="Search topics..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                />
              </div>

              <div className="filter-tabs">
                {categories.map((cat) => (
                  <button
                    key={cat || 'all'}
                    className={`filter-tab ${filterCategory === cat ? 'active' : ''}`}
                    onClick={() => setFilterCategory(cat)}
                  >
                    {!cat ? 'All' : cat}
                  </button>
                ))}
              </div>

              <div className="topics-container">
                {filteredTopics.map((topic) => (
                  <button
                    key={topic.id}
                    className={`topic-item ${selectedTopic?.id === topic.id ? 'active' : ''}`}
                    onClick={() => setSelectedTopic(topic)}
                  >
                    <div className="item-header">
                      <h4 className="item-name">{topic.name}</h4>
                      <span className="category-badge">{topic.category}</span>
                    </div>
                    <p className="item-description">{topic.description.substring(0, 50)}...</p>
                    <div className="item-stats">
                      <span className="stat-item">
                        <span className="stat-icon">📝</span>
                        <span className="stat-val">{topic.flashcard_count}</span>
                      </span>
                      <span className="stat-item">
                        <span className="stat-icon">🎯</span>
                        <span className="stat-val">{topic.avg_accuracy.toFixed(0)}%</span>
                      </span>
                    </div>
                  </button>
                ))}
              </div>
            </div>

            {/* Right Panel - Graph Visualization */}
            <div className="graph-visualization glass-panel">
              {selectedTopic && (
                <>
                  <div className="graph-header">
                    <h2 className="graph-title">{selectedTopic.name}</h2>
                    <span className="graph-category">{selectedTopic.category}</span>
                  </div>

                  <p className="graph-description">{selectedTopic.description}</p>

                  {/* SVG Graph */}
                  <svg className="knowledge-graph" viewBox="0 0 400 300">
                    {/* Center Node */}
                    <circle cx="200" cy="150" r="35" className="node center-node" />
                    <text x="200" y="155" className="node-label" textAnchor="middle">
                      {selectedTopic.name.substring(0, 12)}
                    </text>

                    {/* Related Topics - arranged in circle */}
                    {relatedTopics.map((relTopic, idx) => {
                      const angle = (idx * 360) / Math.max(relatedTopics.length, 1);
                      const radius = 120;
                      const x = 200 + radius * Math.cos((angle * Math.PI) / 180);
                      const y = 150 + radius * Math.sin((angle * Math.PI) / 180);

                      return (
                        <g key={relTopic.id}>
                          <line x1="200" y1="150" x2={x} y2={y} className="edge" />
                          <circle cx={x} cy={y} r="25" className="node related-node" />
                          <text
                            x={x}
                            y={y + 4}
                            className="node-label small"
                            textAnchor="middle"
                            fontSize="11"
                          >
                            {relTopic.name.substring(0, 8)}
                          </text>
                        </g>
                      );
                    })}
                  </svg>

                  {/* Topic Details */}
                  <div className="topic-details">
                    <div className="detail-section">
                      <h4 className="detail-title">GS Papers</h4>
                      <div className="related-tags">
                        {(selectedTopic.gs_papers || []).map((paper) => (
                          <span key={paper} className="topic-tag">
                            {paper}
                          </span>
                        ))}
                      </div>
                    </div>

                    {selectedTopicProgress && (
                      <div className="detail-section">
                        <h4 className="detail-title">Study Progress</h4>
                        <div className="progress-item">
                          <div className="progress-label">
                            <span>Flashcards Learned</span>
                            <span className="progress-value">{selectedTopicProgress.flashcards_learned}</span>
                          </div>
                          <div className="progress-bar">
                            <div
                              className="progress-fill"
                              style={{
                                width: `${Math.min((selectedTopicProgress.flashcards_learned / selectedTopic.flashcard_count * 100), 100)}%`,
                              }}
                            ></div>
                          </div>
                        </div>

                        <div className="progress-item">
                          <div className="progress-label">
                            <span>Accuracy</span>
                            <span className="progress-value">{selectedTopicProgress.overall_accuracy.toFixed(1)}%</span>
                          </div>
                          <div className="progress-bar">
                            <div
                              className="progress-fill"
                              style={{ width: `${selectedTopicProgress.overall_accuracy}%` }}
                            ></div>
                          </div>
                        </div>

                        <div className="progress-item">
                          <div className="progress-label">
                            <span>Completion</span>
                            <span className="progress-value">{selectedTopicProgress.completion_percentage.toFixed(0)}%</span>
                          </div>
                          <div className="progress-bar">
                            <div
                              className="progress-fill"
                              style={{ width: `${selectedTopicProgress.completion_percentage}%` }}
                            ></div>
                          </div>
                        </div>
                      </div>
                    )}

                    <button className="btn-explore">
                      📚 Study This Topic
                    </button>
                  </div>
                </>
              )}
            </div>
          </div>

          {/* Overall Statistics */}
          <div className="graph-stats glass-panel">
            <h3 className="stats-title">📊 Overall Knowledge Map</h3>
            <div className="stats-grid">
              <div className="stat-card">
                <span className="stat-number">{topics.length}</span>
                <span className="stat-label">Total Topics</span>
              </div>
              <div className="stat-card">
                <span className="stat-number">{topics.reduce((sum, t) => sum + t.flashcard_count, 0)}</span>
                <span className="stat-label">Flashcards</span>
              </div>
              <div className="stat-card">
                <span className="stat-number">
                  {topics.length > 0 ? (topics.reduce((sum, t) => sum + t.avg_accuracy, 0) / topics.length).toFixed(0) : 0}%
                </span>
                <span className="stat-label">Average Accuracy</span>
              </div>
              <div className="stat-card">
                <span className="stat-number">{categories.filter((c) => c).length}</span>
                <span className="stat-label">Categories</span>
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
        <Link href="/mock-test" className="nav-item">
          <span className="nav-icon">✅</span>
          <span className="nav-label">Mock Test</span>
        </Link>
        <Link href="/knowledge-graph" className="nav-item active">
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
