'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';

interface DashboardData {
  user: {
    name: string;
    email: string;
  };
  stats: {
    current_streak: number;
    longest_streak: number;
    total_xp: number;
    level: number;
    level_name: string;
    cards_due_today: number;
    cards_reviewed_today: number;
    mastery_percentage: number;
  };
  today_plan: {
    topics_planned: string[];
    topics_completed: string[];
    revision_minutes_target: number;
    revision_minutes_actual: number;
    plan_structure: Array<{
      time_block: string;
      topics: string[];
      duration_min: number;
    }>;
  };
  weak_areas: Array<{
    topic: string;
    weakness_score: number;
  }>;
}

const LEVEL_NAMES: Record<number, string> = {
  1: 'Aspirant',
  2: 'Scholar',
  3: 'Expert',
  4: 'Champion',
  5: 'IAS Ready',
};

export default function Dashboard() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        setLoading(true);
        // TODO: Replace with actual API calls once backend is ready
        // For now, use mock data
        const mockData: DashboardData = {
          user: {
            name: 'IAS Aspirant',
            email: 'user@example.com',
          },
          stats: {
            current_streak: 7,
            longest_streak: 21,
            total_xp: 450,
            level: 2,
            level_name: LEVEL_NAMES[2],
            cards_due_today: 25,
            cards_reviewed_today: 12,
            mastery_percentage: 68,
          },
          today_plan: {
            topics_planned: ['GS1-History', 'GS2-Polity', 'GS3-Science'],
            topics_completed: ['GS1-History'],
            revision_minutes_target: 240,
            revision_minutes_actual: 45,
            plan_structure: [
              {
                time_block: 'Morning (6-9 AM)',
                topics: ['GS1-History', 'GS2-Polity'],
                duration_min: 120,
              },
              {
                time_block: 'Afternoon (2-5 PM)',
                topics: ['GS3-Science', 'Optional'],
                duration_min: 120,
              },
            ],
          },
          weak_areas: [
            { topic: 'Modern India', weakness_score: 45 },
            { topic: 'Economy', weakness_score: 38 },
            { topic: 'Geography', weakness_score: 35 },
          ],
        };

        setData(mockData);
        setError(null);
      } catch (err) {
        setError('Failed to load dashboard data');
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  if (loading) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="loading-state">Loading dashboard...</div>
          </div>
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="dashboard-wrapper">
        <div className="dashboard-container">
          <Sidebar />
          <div className="main-content">
            <div className="error-state">{error || 'Failed to load data'}</div>
          </div>
        </div>
      </div>
    );
  }

  const greeting = getGreeting();
  const xpToNextLevel = getXPToNextLevel(data.stats.level, data.stats.total_xp);
  const progressPercent = getProgressPercent(data.stats.level, data.stats.total_xp);

  return (
    <div className="dashboard-wrapper">
      <div className="dashboard-container">
        <Sidebar />
        <div className="main-content">
          {/* Header Section */}
          <div className="dashboard-header">
            <div className="greeting-section">
              <h1 className="greeting-title">{greeting}</h1>
              <p className="greeting-subtitle">
                {data.stats.cards_due_today} cards due today • Keep your {data.stats.current_streak}-day streak alive!
              </p>
            </div>
            <div className="level-badge">
              <div className="level-circle">
                <span className="level-number">{data.stats.level}</span>
              </div>
              <div className="level-info">
                <p className="level-name">{LEVEL_NAMES[data.stats.level]}</p>
                <p className="level-xp">{data.stats.total_xp} XP</p>
              </div>
            </div>
          </div>

          {/* XP Progress Bar */}
          <div className="xp-progress-section glass-panel">
            <div className="xp-header">
              <span className="xp-label">Progress to next level</span>
              <span className="xp-value">{xpToNextLevel} XP to go</span>
            </div>
            <div className="progress-bar">
              <div className="progress-fill" style={{ width: `${progressPercent}%` }}></div>
            </div>
          </div>

          {/* Stats Grid */}
          <div className="stats-grid">
            <StatCard
              icon="🔥"
              label="Current Streak"
              value={data.stats.current_streak}
              unit="days"
              highlight={true}
            />
            <StatCard
              icon="⭐"
              label="Longest Streak"
              value={data.stats.longest_streak}
              unit="days"
              highlight={false}
            />
            <StatCard
              icon="✅"
              label="Review Progress"
              value={data.stats.cards_reviewed_today}
              unit={`/ ${data.stats.cards_due_today}`}
              highlight={false}
            />
            <StatCard
              icon="📊"
              label="Mastery"
              value={data.stats.mastery_percentage}
              unit="%"
              highlight={false}
            />
          </div>

          {/* Two Column Layout */}
          <div className="dashboard-grid">
            {/* Today&apos;s Plan */}
            <div className="plan-section glass-panel">
              <div className="panel-header">
                <h2 className="panel-title">📅 Today&apos;s Plan</h2>
                <span className="progress-time">
                  {data.today_plan.revision_minutes_actual} / {data.today_plan.revision_minutes_target} min
                </span>
              </div>

              <div className="plan-blocks">
                {data.today_plan.plan_structure.map((block, idx) => (
                  <div key={idx} className="plan-block">
                    <div className="block-time">{block.time_block}</div>
                    <div className="block-topics">
                      {block.topics.map((topic, topicIdx) => (
                        <span key={topicIdx} className="topic-badge">
                          {topic}
                        </span>
                      ))}
                    </div>
                    <div className="block-duration">{block.duration_min} min</div>
                  </div>
                ))}
              </div>

              <Link href="/revision" className="btn-primary-full">
                Start Revision
              </Link>
            </div>

            {/* Weak Areas */}
            <div className="weak-areas-section glass-panel">
              <div className="panel-header">
                <h2 className="panel-title">📉 Weak Areas</h2>
                <span className="areas-count">{data.weak_areas.length}</span>
              </div>

              <div className="weak-areas-list">
                {data.weak_areas.map((area, idx) => (
                  <div key={idx} className="weak-area-item">
                    <div className="weak-area-name">{area.topic}</div>
                    <div className="weakness-bar">
                      <div
                        className="weakness-fill"
                        style={{ width: `${area.weakness_score}%` }}
                      ></div>
                    </div>
                    <div className="weakness-score">{area.weakness_score}%</div>
                  </div>
                ))}
              </div>

              <Link href="/planner" className="btn-secondary-full">
                Focus on Weak Areas
              </Link>
            </div>
          </div>

          {/* Quick Actions */}
          <div className="quick-actions glass-panel">
            <h3 className="actions-title">Quick Start</h3>
            <div className="actions-grid">
              <Link href="/revision" className="action-btn">
                <span className="action-icon">🎴</span>
                <span className="action-label">Flashcards</span>
              </Link>
              <Link href="/pyq" className="action-btn">
                <span className="action-icon">📝</span>
                <span className="action-label">PYQ</span>
              </Link>
              <Link href="/mcq" className="action-btn">
                <span className="action-icon">❓</span>
                <span className="action-label">MCQ Quiz</span>
              </Link>
              <Link href="/answer-writing" className="action-btn">
                <span className="action-icon">✍️</span>
                <span className="action-label">Mains Practice</span>
              </Link>
              <Link href="/current-affairs" className="action-btn">
                <span className="action-icon">📰</span>
                <span className="action-label">Current Affairs</span>
              </Link>
              <Link href="/mock-test" className="action-btn">
                <span className="action-icon">📋</span>
                <span className="action-label">Mock Test</span>
              </Link>
              <Link href="/knowledge-graph" className="action-btn">
                <span className="action-icon">🔗</span>
                <span className="action-label">Knowledge Graph</span>
              </Link>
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
        <Link href="/dashboard" className="nav-item active">
          <span className="nav-icon">📊</span>
          <span className="nav-label">Dashboard</span>
        </Link>
        <Link href="/revision" className="nav-item">
          <span className="nav-icon">🎴</span>
          <span className="nav-label">Flashcards</span>
          <span className="nav-badge">12</span>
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
            <p className="profile-status">Level 2</p>
          </div>
        </Link>
      </div>
    </div>
  );
}

interface StatCardProps {
  icon: string;
  label: string;
  value: number;
  unit: string;
  highlight?: boolean;
}

function StatCard({ icon, label, value, unit, highlight = false }: StatCardProps) {
  return (
    <div className={`stat-card glass-panel ${highlight ? 'highlight' : ''}`}>
      <div className="stat-icon">{icon}</div>
      <div className="stat-content">
        <p className="stat-label">{label}</p>
        <p className="stat-value">
          {value} <span className="stat-unit">{unit}</span>
        </p>
      </div>
    </div>
  );
}

function getGreeting(): string {
  const hour = new Date().getHours();
  if (hour < 12) return '☀️ Good Morning!';
  if (hour < 18) return '🌤️ Good Afternoon!';
  return '🌙 Good Evening!';
}

function getXPToNextLevel(level: number, xp: number): number {
  const xpThresholds: Record<number, number> = {
    1: 100,
    2: 300,
    3: 700,
    4: 1500,
    5: Infinity,
  };
  const currentThreshold = xpThresholds[level] || 100;
  const previousThreshold = level > 1 ? xpThresholds[level - 1] : 0;
  return Math.max(0, currentThreshold - xp);
}

function getProgressPercent(level: number, xp: number): number {
  const xpThresholds: Record<number, number> = {
    1: 100,
    2: 300,
    3: 700,
    4: 1500,
    5: Infinity,
  };
  const currentThreshold = xpThresholds[level] || 100;
  const rangeSize = currentThreshold - (level > 1 ? xpThresholds[level - 1] : 0);
  const currentProgress = xp - (level > 1 ? xpThresholds[level - 1] : 0);
  return Math.min(100, (currentProgress / rangeSize) * 100);
}
