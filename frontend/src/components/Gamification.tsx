'use client';

import { useState, useEffect } from 'react';

interface GamificationData {
  currentXP: number;
  totalXPForCurrentLevel: number;
  level: number;
  nextLevelXP: number;
  streak: number;
  badges: string[];
  totalBadges: number;
}

export default function GamificationComponents() {
  const [gamification, setGamification] = useState<GamificationData>({
    currentXP: 2450,
    totalXPForCurrentLevel: 5000,
    level: 5,
    nextLevelXP: 7500,
    streak: 12,
    badges: ['First Flashcard', 'Quiz Master', 'Streak 7', 'Week Warrior', 'PYQ Champion'],
    totalBadges: 8,
  });

  return (
    <div className="gamification-demo">
      <div className="components-grid">
        <XPProgressBar current={gamification.currentXP} total={gamification.totalXPForCurrentLevel} />
        <LevelBadge level={gamification.level} nextLevelXP={gamification.nextLevelXP} />
        <StreakFlame streak={gamification.streak} />
        <BadgeShowcase badges={gamification.badges} totalBadges={gamification.totalBadges} />
      </div>
    </div>
  );
}

// XP Progress Bar Component
interface XPProgressBarProps {
  current: number;
  total: number;
}

export function XPProgressBar({ current, total }: XPProgressBarProps) {
  const percentage = (current / total) * 100;

  return (
    <div className="xp-progress-container">
      <div className="xp-header">
        <span className="xp-label">⭐ Experience</span>
        <span className="xp-value">
          {current} / {total}
        </span>
      </div>
      <div className="xp-bar-wrapper">
        <div className="xp-bar">
          <div className="xp-fill" style={{ width: `${percentage}%` }}></div>
        </div>
        <span className="xp-percentage">{percentage.toFixed(0)}%</span>
      </div>
      <div className="xp-milestone">
        {percentage >= 100 ? (
          <span className="milestone-complete">✓ Level Up!</span>
        ) : (
          <span className="milestone-pending">{total - current} XP to next level</span>
        )}
      </div>
    </div>
  );
}

// Level Badge Component
interface LevelBadgeProps {
  level: number;
  nextLevelXP: number;
}

export function LevelBadge({ level, nextLevelXP }: LevelBadgeProps) {
  const getLevelColor = (lvl: number) => {
    if (lvl <= 2) return '#818cf8'; // Blue
    if (lvl <= 4) return '#22c55e'; // Green
    if (lvl <= 6) return '#f59e0b'; // Orange
    if (lvl <= 8) return '#ef4444'; // Red
    return '#d946ef'; // Purple
  };

  return (
    <div className="level-badge-container">
      <div className="level-badge" style={{ borderColor: getLevelColor(level) }}>
        <div className="level-number">{level}</div>
        <div className="level-name">LEVEL {level}</div>
      </div>
      <div className="level-info">
        <p className="level-title">
          {level <= 2 && 'Novice Scholar'}
          {level > 2 && level <= 4 && 'Dedicated Learner'}
          {level > 4 && level <= 6 && 'Knowledge Seeker'}
          {level > 6 && level <= 8 && 'Expert Aspirant'}
          {level > 8 && 'Master Student'}
        </p>
        <p className="level-progress">{nextLevelXP.toLocaleString()} XP to next level</p>
      </div>
    </div>
  );
}

// Streak Flame Component
interface StreakFlameProps {
  streak: number;
}

export function StreakFlame({ streak }: StreakFlameProps) {
  const getStreakBadge = (count: number) => {
    if (count >= 30) return '🔥🔥🔥';
    if (count >= 14) return '🔥🔥';
    if (count >= 7) return '🔥';
    return '⏳';
  };

  const getStreakMessage = (count: number) => {
    if (count === 0) return 'Start studying to build your streak!';
    if (count < 7) return 'You\'re on fire! Keep it going!';
    if (count < 14) return 'Incredible consistency! Week strong!';
    if (count < 30) return 'Amazing dedication! Two weeks strong!';
    return 'Unstoppable! A true UPSC warrior!';
  };

  return (
    <div className="streak-container">
      <div className="streak-header">
        <span className="streak-label">🔥 Study Streak</span>
        <span className="streak-number">{streak} days</span>
      </div>
      <div className="streak-display">
        <span className="streak-badge">{getStreakBadge(streak)}</span>
        <div className="streak-details">
          <p className="streak-message">{getStreakMessage(streak)}</p>
          {streak > 0 && (
            <p className="streak-milestone">
              {streak >= 7 && '✓ Week milestone reached!'}
              {streak >= 14 && ' ✓ 2-week achievement unlocked!'}
              {streak >= 30 && ' ✓ Monthly champion!'}
            </p>
          )}
        </div>
      </div>
    </div>
  );
}

// Badge Showcase Component
interface BadgeShowcaseProps {
  badges: string[];
  totalBadges: number;
}

export function BadgeShowcase({ badges, totalBadges }: BadgeShowcaseProps) {
  const badgeEmojis: Record<string, string> = {
    'First Flashcard': '📝',
    'Quiz Master': '🎯',
    'Streak 7': '🔥',
    'Week Warrior': '⚔️',
    'PYQ Champion': '🏆',
    'MCQ Expert': '❓',
    'Writing Star': '✍️',
    'Consistency': '📅',
  };

  return (
    <div className="badge-showcase-container">
      <div className="badge-header">
        <span className="badge-label">🏅 Achievements</span>
        <span className="badge-count">
          {badges.length} / {totalBadges}
        </span>
      </div>
      <div className="badges-grid">
        {badges.map((badge) => (
          <div key={badge} className="badge-item earned">
            <span className="badge-emoji">{badgeEmojis[badge] || '⭐'}</span>
            <span className="badge-name">{badge}</span>
          </div>
        ))}
        {Array.from({ length: totalBadges - badges.length }).map((_, i) => (
          <div key={`locked-${i}`} className="badge-item locked">
            <span className="badge-emoji">🔒</span>
            <span className="badge-name">Locked</span>
          </div>
        ))}
      </div>
    </div>
  );
}

// Achievement Toast Notification Component
interface AchievementToastProps {
  badgeName: string;
  badgeEmoji: string;
  isVisible: boolean;
  onDismiss: () => void;
}

export function AchievementToast({
  badgeName,
  badgeEmoji,
  isVisible,
  onDismiss,
}: AchievementToastProps) {
  useEffect(() => {
    if (isVisible) {
      const timer = setTimeout(onDismiss, 4000);
      return () => clearTimeout(timer);
    }
  }, [isVisible, onDismiss]);

  if (!isVisible) return null;

  return (
    <div className="achievement-toast">
      <div className="toast-content">
        <span className="toast-emoji">{badgeEmoji}</span>
        <div className="toast-text">
          <p className="toast-title">Achievement Unlocked!</p>
          <p className="toast-subtitle">{badgeName}</p>
        </div>
      </div>
      <button className="toast-close" onClick={onDismiss}>
        ✕
      </button>
    </div>
  );
}

// XP Notification Toast Component
interface XPToastProps {
  amount: number;
  activity: string;
  isVisible: boolean;
  onDismiss: () => void;
}

export function XPToast({ amount, activity, isVisible, onDismiss }: XPToastProps) {
  useEffect(() => {
    if (isVisible) {
      const timer = setTimeout(onDismiss, 3000);
      return () => clearTimeout(timer);
    }
  }, [isVisible, onDismiss]);

  if (!isVisible) return null;

  return (
    <div className="xp-toast">
      <div className="xp-toast-content">
        <span className="xp-toast-emoji">⭐</span>
        <div className="xp-toast-text">
          <p className="xp-toast-amount">+{amount} XP</p>
          <p className="xp-toast-activity">{activity}</p>
        </div>
      </div>
    </div>
  );
}
