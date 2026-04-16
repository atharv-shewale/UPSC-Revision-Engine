'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { currentAffairsAPI, CurrentAffair, UserCANote } from '@/lib/api-services';

interface CANoteLocal extends UserCANote {
  affair_id?: number;
}

export default function CurrentAffairsPage() {
  const [affairs, setAffairs] = useState<CurrentAffair[]>([]);
  const [selectedIdx, setSelectedIdx] = useState(0);
  const [notes, setNotes] = useState<CANoteLocal[]>([]);
  const [newNote, setNewNote] = useState('');
  const [newTags, setNewTags] = useState('');
  const [filterCategory, setFilterCategory] = useState('');
  const [filterImportance, setFilterImportance] = useState(0);
  const [searchTerm, setSearchTerm] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchAffairs();
  }, []);

  const fetchAffairs = async () => {
    try {
      setLoading(true);
      setError('');
      
      const data = await currentAffairsAPI.listAffairs(
        filterCategory || undefined,
        filterImportance || undefined,
        50,
        0
      );
      
      setAffairs(data || []);
      if (data && data.length > 0) {
        setSelectedIdx(0);
        fetchNotes(data[0].id);
      }
    } catch (err) {
      console.error('Error fetching current affairs:', err);
      setError('Failed to load current affairs. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const fetchNotes = async (affairId: number) => {
    try {
      const notesData = await currentAffairsAPI.getNotes(affairId);
      setNotes(notesData ? notesData.map(n => ({ ...n, affair_id: affairId })) : []);
    } catch (err) {
      console.error('Error fetching notes:', err);
    }
  };

  const addNote = async () => {
    if (!newNote.trim()) return;

    try {
      const currentAffair = affairs[selectedIdx];
      if (!currentAffair) return;

      const tags = newTags
        .split(',')
        .map(t => t.trim())
        .filter(t => t.length > 0);

      const noteData = await currentAffairsAPI.addNote(
        currentAffair.id,
        newNote,
        tags
      );

      if (noteData) {
        setNotes([...notes, { ...noteData, affair_id: currentAffair.id }]);
        setNewNote('');
        setNewTags('');
      }
    } catch (err) {
      console.error('Error adding note:', err);
      alert('Failed to add note. Please try again.');
    }
  };

  const deleteNote = async (noteId: number) => {
    try {
      const currentAffair = affairs[selectedIdx];
      if (!currentAffair) return;

      await currentAffairsAPI.deleteNote(currentAffair.id, noteId);
      setNotes(notes.filter(n => n.id !== noteId));
    } catch (err) {
      console.error('Error deleting note:', err);
      alert('Failed to delete note. Please try again.');
    }
  };

  const filteredAffairs = affairs.filter(a => {
    const matchesCategory = !filterCategory || a.category === filterCategory;
    const matchesImportance = filterImportance === 0 || a.importance === filterImportance;
    const matchesSearch = a.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         a.description.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         a.linked_topics.some(t => t.toLowerCase().includes(searchTerm.toLowerCase()));
    return matchesCategory && matchesImportance && matchesSearch;
  });

  if (loading) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="loading-state">Loading Current Affairs...</div>
          </div>
        </div>
      </div>
    );
  }

  if (affairs.length === 0) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="page-header">
              <Link href="/dashboard" className="back-link">
                ← Dashboard
              </Link>
              <h1 className="page-title">📰 Current Affairs</h1>
            </div>
            <div className="error-state">
              {error || 'No current affairs available.'}
            </div>
          </div>
        </div>
      </div>
    );
  }

  const currentAffair = affairs[selectedIdx];
  const affairNotes = notes.filter(n => n.affair_id === currentAffair?.id);

  return (
    <div className="dashboard-wrapper">
      <div className="dashboard-container">
        <Sidebar />
        <div className="main-content">
          <div className="page-header">
            <Link href="/dashboard" className="back-link">
              ← Dashboard
            </Link>
            <h1 className="page-title">📰 Current Affairs</h1>
          </div>

          {error && <div className="error-message">{error}</div>}

          <div className="ca-grid">
            {/* Left Panel - Affairs List */}
            <div className="ca-list-panel glass-panel">
              <div className="list-header">
                <h3 className="list-title">News & Updates</h3>
                <span className="news-count">{filteredAffairs.length}</span>
              </div>

              <div className="search-box ca-search">
                <input
                  type="text"
                  className="search-input"
                  placeholder="Search affairs..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                />
              </div>

              <div className="filter-section">
                <label className="filter-label">Category</label>
                <select
                  className="filter-select"
                  value={filterCategory}
                  onChange={(e) => setFilterCategory(e.target.value)}
                >
                  <option value="">All Categories</option>
                  <option value="Politics">Politics</option>
                  <option value="Economy">Economy</option>
                  <option value="Environment">Environment</option>
                  <option value="Education">Education</option>
                  <option value="Science">Science</option>
                  <option value="Technology">Technology</option>
                </select>

                <label className="filter-label" style={{ marginTop: '12px' }}>Importance Level</label>
                <select
                  className="filter-select"
                  value={filterImportance}
                  onChange={(e) => setFilterImportance(Number(e.target.value))}
                >
                  <option value={0}>All Levels</option>
                  <option value={5}>⭐⭐⭐⭐⭐ Critical</option>
                  <option value={4}>⭐⭐⭐⭐ High</option>
                  <option value={3}>⭐⭐⭐ Medium</option>
                  <option value={2}>⭐⭐ Low</option>
                  <option value={1}>⭐ Minimal</option>
                </select>
              </div>

              <div className="affairs-container">
                {filteredAffairs.map((affair, idx) => (
                  <button
                    key={affair.id}
                    className={`affair-card ${selectedIdx === affairs.indexOf(affair) ? 'active' : ''}`}
                    onClick={() => {
                      setSelectedIdx(affairs.indexOf(affair));
                      fetchNotes(affair.id);
                    }}
                  >
                    <div className="affair-header">
                      <h4 className="affair-title">{affair.title}</h4>
                      <span className={`importance-badge imp-${affair.importance}`}>
                        {'★'.repeat(affair.importance)}
                      </span>
                    </div>
                    <p className="affair-excerpt">{affair.description.substring(0, 80)}...</p>
                    <div className="affair-meta">
                      <span className="date-badge">
                        {new Date(affair.published_date).toLocaleDateString()}
                      </span>
                      <span className="source-badge">{affair.source}</span>
                    </div>
                  </button>
                ))}
              </div>
            </div>

            {/* Right Panel - Details & Notes */}
            <div className="ca-details-panel">
              {/* Affair Details */}
              <div className="affair-details glass-panel">
                <div className="details-header">
                  <h2 className="details-title">{currentAffair.title}</h2>
                  <div className="details-meta">
                    <span className="meta-date">
                      📅 {new Date(currentAffair.published_date).toLocaleDateString()}
                    </span>
                    <span className="meta-source">📌 {currentAffair.source}</span>
                  </div>
                </div>

                <p className="affair-content">{currentAffair.description}</p>

                {currentAffair.key_points && currentAffair.key_points.length > 0 && (
                  <div className="keypoints-section">
                    <h4 className="section-title">Key Points</h4>
                    <ul className="keypoints-list">
                      {currentAffair.key_points.map((point, idx) => (
                        <li key={idx} className="keypoint-item">{point}</li>
                      ))}
                    </ul>
                  </div>
                )}

                <div className="topics-section">
                  <h4 className="section-title">Linked Topics</h4>
                  <div className="topics-list">
                    {(currentAffair.linked_topics || []).map((topic, idx) => (
                      <span key={idx} className="topic-badge">
                        {topic}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="syllabus-section">
                  <h4 className="section-title">Syllabus References</h4>
                  <div className="syllabus-list">
                    {(currentAffair.syllabus_papers || []).map((paper, idx) => (
                      <div key={idx} className="syllabus-item">
                        <span className="syllabus-icon">📚</span>
                        <span className="syllabus-text">{paper}</span>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="tags-section">
                  <h4 className="section-title">Keywords</h4>
                  <div className="tags-list">
                    {(currentAffair.keywords || []).map((keyword, idx) => (
                      <span key={idx} className="tag-badge">
                        #{keyword}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="category-section">
                  <h4 className="section-title">Category</h4>
                  <span className="category-badge">{currentAffair.category}</span>
                </div>
              </div>

              {/* Notes Section */}
              <div className="notes-section glass-panel">
                <h3 className="notes-title">💡 My Notes ({affairNotes.length})</h3>

                <div className="note-input-section">
                  <textarea
                    className="note-input"
                    placeholder="Add your notes about this current affair..."
                    value={newNote}
                    onChange={(e) => setNewNote(e.target.value)}
                  />
                  <input
                    type="text"
                    className="note-tags-input"
                    placeholder="Tags (comma-separated, optional)"
                    value={newTags}
                    onChange={(e) => setNewTags(e.target.value)}
                  />
                  <button
                    className="btn-add-note"
                    onClick={addNote}
                    disabled={!newNote.trim()}
                  >
                    Add Note
                  </button>
                </div>

                <div className="notes-list">
                  {affairNotes.length > 0 ? (
                    affairNotes.map(note => (
                      <div key={note.id} className="note-item">
                        <p className="note-text">{note.note_text}</p>
                        {note.personal_tags && note.personal_tags.length > 0 && (
                          <div className="note-tags">
                            {note.personal_tags.map((tag, idx) => (
                              <span key={idx} className="note-tag">#{tag}</span>
                            ))}
                          </div>
                        )}
                        <div className="note-footer">
                          <span className="note-date">
                            {new Date(note.created_at).toLocaleDateString()}
                          </span>
                          <button
                            className="btn-delete-note"
                            onClick={() => deleteNote(note.id)}
                          >
                            ✕
                          </button>
                        </div>
                      </div>
                    ))
                  ) : (
                    <p className="no-notes">No notes yet. Add your thoughts!</p>
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

  if (loading) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="loading-state">Loading Current Affairs...</div>
          </div>
        </div>
      </div>
    );
  }

  const currentAffair = affairs[selectedIdx];
  const affairNotes = notes.filter((n) => n.ca_id === currentAffair.id);

  return (
    <div className="dashboard-wrapper">
      <div className="dashboard-container">
        <Sidebar />
        <div className="main-content">
          <div className="page-header">
            <Link href="/dashboard" className="back-link">
              ← Dashboard
            </Link>
            <h1 className="page-title">📰 Current Affairs</h1>
          </div>

          <div className="ca-grid">
            {/* Left Panel - Affairs List */}
            <div className="ca-list-panel glass-panel">
              <div className="list-header">
                <h3 className="list-title">News & Updates</h3>
                <span className="news-count">{filteredAffairs.length}</span>
              </div>

              <div className="search-box ca-search">
                <input
                  type="text"
                  className="search-input"
                  placeholder="Search affairs..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                />
              </div>

              <div className="filter-section">
                <label className="filter-label">Importance Level</label>
                <select
                  className="filter-select"
                  value={filterImportance}
                  onChange={(e) => setFilterImportance(Number(e.target.value))}
                >
                  <option value={0}>All Levels</option>
                  <option value={5}>⭐⭐⭐⭐⭐ Critical</option>
                  <option value={4}>⭐⭐⭐⭐ High</option>
                  <option value={3}>⭐⭐⭐ Medium</option>
                </select>
              </div>

              <div className="affairs-container">
                {filteredAffairs.map((affair, idx) => (
                  <button
                    key={affair.id}
                    className={`affair-card ${selectedIdx === affairs.indexOf(affair) ? 'active' : ''}`}
                    onClick={() => setSelectedIdx(affairs.indexOf(affair))}
                  >
                    <div className="affair-header">
                      <h4 className="affair-title">{affair.title}</h4>
                      <span className={`importance-badge imp-${affair.importance}`}>
                        {'★'.repeat(affair.importance)}
                      </span>
                    </div>
                    <p className="affair-excerpt">{affair.content.substring(0, 80)}...</p>
                    <div className="affair-meta">
                      <span className="date-badge">{new Date(affair.date).toLocaleDateString()}</span>
                      <span className="source-badge">{affair.source}</span>
                    </div>
                  </button>
                ))}
              </div>
            </div>

            {/* Right Panel - Details & Notes */}
            <div className="ca-details-panel">
              {/* Affair Details */}
              <div className="affair-details glass-panel">
                <div className="details-header">
                  <h2 className="details-title">{currentAffair.title}</h2>
                  <div className="details-meta">
                    <span className="meta-date">📅 {new Date(currentAffair.date).toLocaleDateString()}</span>
                    <span className="meta-source">📌 {currentAffair.source}</span>
                  </div>
                </div>

                <p className="affair-content">{currentAffair.content}</p>

                <div className="topics-section">
                  <h4 className="section-title">Linked Topics</h4>
                  <div className="topics-list">
                    {currentAffair.linked_topics.map((topic, idx) => (
                      <span key={idx} className="topic-badge">
                        {topic}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="syllabus-section">
                  <h4 className="section-title">Syllabus References</h4>
                  <div className="syllabus-list">
                    {currentAffair.syllabus_refs.map((ref, idx) => (
                      <div key={idx} className="syllabus-item">
                        <span className="syllabus-icon">📚</span>
                        <span className="syllabus-text">{ref}</span>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="tags-section">
                  <h4 className="section-title">Tags</h4>
                  <div className="tags-list">
                    {currentAffair.tags.map((tag, idx) => (
                      <span key={idx} className="tag-badge">
                        #{tag}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              {/* Notes Section */}
              <div className="notes-section glass-panel">
                <h3 className="notes-title">💡 My Notes</h3>

                <div className="note-input-section">
                  <textarea
                    className="note-input"
                    placeholder="Add your notes about this current affair..."
                    value={newNote}
                    onChange={(e) => setNewNote(e.target.value)}
                  />
                  <button
                    className="btn-add-note"
                    onClick={addNote}
                    disabled={!newNote.trim()}
                  >
                    Add Note
                  </button>
                </div>

                <div className="notes-list">
                  {affairNotes.length > 0 ? (
                    affairNotes.map((note) => (
                      <div key={note.id} className="note-item">
                        <p className="note-text">{note.note}</p>
                        <div className="note-footer">
                          <span className="note-date">
                            {new Date(note.created_at).toLocaleDateString()}
                          </span>
                          <button
                            className="btn-delete-note"
                            onClick={() => deleteNote(note.id)}
                          >
                            ✕
                          </button>
                        </div>
                      </div>
                    ))
                  ) : (
                    <p className="no-notes">No notes yet. Add your thoughts!</p>
                  )}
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
        <Link href="/current-affairs" className="nav-item active">
          <span className="nav-icon">📰</span>
          <span className="nav-label">Current Affairs</span>
        </Link>
        <Link href="/mock-test" className="nav-item">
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
