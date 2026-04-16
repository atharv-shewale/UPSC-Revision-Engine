'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { XPProgressBar, LevelBadge, StreakFlame, BadgeShowcase } from '@/components/Gamification';
import { userAPI, gamificationAPI, UserProfile, UserStats, GamificationStats } from '@/lib/api-services';

interface CombinedProfile {
  user: UserProfile;
  stats: UserStats;
  gamification: GamificationStats;
}

export default function ProfilePage() {
  const [profile, setProfile] = useState<CombinedProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchProfile();
  }, []);

  const fetchProfile = async () => {
    try {
      setLoading(true);
      setError(null);
      const [userProfile, userStats, gamStats] = await Promise.all([
        userAPI.getProfile(),
        userAPI.getStats(),
        gamificationAPI.getStats(),
      ]);
      setProfile({
        user: userProfile,
        stats: userStats,
        gamification: gamStats,
      });
    } catch (err) {
      console.error('Error fetching profile:', err);
      setError('Failed to load profile. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="loading-state">Loading Profile...</div>
          </div>
        </div>
      </div>
    );
  }

  if (error || !profile) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="error-state" style={{ padding: '20px', color: '#ff6b6b', textAlign: 'center' }}>
              {error || 'Failed to load profile'}
              <br />
              <button 
                onClick={fetchProfile}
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
            <h1 className="page-title">👤 My Profile</h1>
          </div>

          {/* Profile Header Card */}
          <div className="profile-header glass-panel">
            <div className="profile-top">
              <div className="profile-avatar-large">👤</div>
              <div className="profile-intro">
                <h2 className="profile-name">{profile.user.name}</h2>
                <p className="profile-email">{profile.user.email}</p>
                <p className="profile-joined">Member since {new Date(profile.user.created_at).toLocaleDateString()}</p>
              </div>
            </div>

            <div className="profile-badges">
              <div className="badge-stat">
                <span className="stat-icon">📚</span>
                <div className="stat-content">
                  <p className="stat-label">Study Hours</p>
                  <p className="stat-value">{profile.stats.total_study_hours}</p>
                </div>
              </div>
              <div className="badge-stat">
                <span className="stat-icon">🏆</span>
                <div className="stat-content">
                  <p className="stat-label">Achievements</p>
                  <p className="stat-value">
                    {profile.gamification.badges.length}/{profile.gamification.total_badges}
                  </p>
                </div>
              </div>
              <div className="badge-stat">
                <span className="stat-icon">🔥</span>
                <div className="stat-content">
                  <p className="stat-label">Streak</p>
                  <p className="stat-value">{profile.stats.streak_days} days</p>
                </div>
              </div>
            </div>
          </div>

          {/* Gamification Section */}
          <div className="profile-gamification">
            <h3 className="section-title">📊 Gamification Stats</h3>
            <div className="gamification-grid">
              <XPProgressBar
                current={profile.gamification.current_xp}
                total={profile.gamification.total_xp_for_level}
              />
              <LevelBadge
                level={profile.gamification.level}
                nextLevelXP={profile.gamification.next_level_xp}
              />
              <StreakFlame streak={profile.stats.streak_days} />
            </div>
          </div>

          {/* Achievements Section */}
          <div className="profile-achievements glass-panel">
            <h3 className="section-title">🏅 Achievements</h3>
            <div style={{ width: '100%' }}>
              <BadgeShowcase
                badges={profile.gamification.badges}
                totalBadges={profile.gamification.total_badges}
              />
            </div>
          </div>

          {/* Study Statistics */}
          <div className="profile-stats-section glass-panel">
            <h3 className="section-title">📈 Study Statistics</h3>
            <div className="stats-cards-grid">
              <div className="stats-card-item">
                <div className="card-icon">�</div>
                <p className="card-label">Level</p>
                <p className="card-value">{profile.gamification.level}</p>
                <p className="card-subtext">Current Level</p>
              </div>

              <div className="stats-card-item">
                <div className="card-icon">⭐</div>
                <p className="card-label">XP</p>
                <p className="card-value">{profile.gamification.current_xp}</p>
                <p className="card-subtext">Total XP</p>
              </div>

              <div className="stats-card-item">
                <div className="card-icon">🔥</div>
                <p className="card-label">Streak</p>
                <p className="card-value">{profile.stats.streak_days}</p>
                <p className="card-subtext">Days</p>
              </div>

              <div className="stats-card-item">
                <div className="card-icon">📝</div>
                <p className="card-label">Study</p>
                <p className="card-value">{profile.stats.total_study_hours}</p>
                <p className="card-subtext">Hours</p>
              </div>
            </div>
          </div>

          {/* Learning Paths */}
          <div className="profile-paths glass-panel">
            <h3 className="section-title">📚 Active Learning Paths</h3>
            <div className="paths-list">
              <div className="path-item">
                <div className="path-header">
                  <span className="path-emoji">📖</span>
                  <div className="path-info">
                    <p className="path-title">GS Paper 1: History</p>
                    <p className="path-desc">Medieval & Modern India</p>
                  </div>
                </div>
                <div className="path-progress">
                  <div className="progress-bar">
                    <div className="progress-fill" style={{ width: '72%' }}></div>
                  </div>
                  <span className="progress-text">72% complete</span>
                </div>
              </div>

              <div className="path-item">
                <div className="path-header">
                  <span className="path-emoji">⚖️</span>
                  <div className="path-info">
                    <p className="path-title">GS Paper 2: Polity</p>
                    <p className="path-desc">Constitution & Governance</p>
                  </div>
                </div>
                <div className="path-progress">
                  <div className="progress-bar">
                    <div className="progress-fill" style={{ width: '58%' }}></div>
                  </div>
                  <span className="progress-text">58% complete</span>
                </div>
              </div>

              <div className="path-item">
                <div className="path-header">
                  <span className="path-emoji">💰</span>
                  <div className="path-info">
                    <p className="path-title">GS Paper 3: Economy</p>
                    <p className="path-desc">Indian Economic System</p>
                  </div>
                </div>
                <div className="path-progress">
                  <div className="progress-bar">
                    <div className="progress-fill" style={{ width: '45%' }}></div>
                  </div>
                  <span className="progress-text">45% complete</span>
                </div>
              </div>
            </div>
          </div>

          {/* Settings & Actions */}
          <div className="profile-actions glass-panel">
            <div className="actions-grid">
              <button className="action-btn primary">
                ⚙️ Edit Profile
              </button>
              <button className="action-btn">
                📥 Download Progress
              </button>
              <button className="action-btn">
                🔔 Notification Settings
              </button>
              <button className="action-btn danger">
                🚪 Logout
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
          <span className="nav-icon">📋</span>
          <span className="nav-label">Mock Test</span>
        </Link>
        <Link href="/knowledge-graph" className="nav-item">
          <span className="nav-icon">🔗</span>
          <span className="nav-label">Knowledge Graph</span>
        </Link>
      </nav>

      <div className="sidebar-footer">
        <Link href="/profile" className="profile-link">
          <div className="profile-avatar">👤</div>
          <div className="profile-info">
            <p className="profile-name">Profile</p>
            <p className="profile-status">Level 5</p>
          </div>
        </Link>
      </div>
    </div>
  );
}
