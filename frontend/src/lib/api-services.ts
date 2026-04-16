import { apiFetch } from './api';

// ═══════════════════════════════════════════════════════════════════════
// MCQ API ENDPOINTS
// ═══════════════════════════════════════════════════════════════════════

export interface MCQQuestion {
  id: number;
  question_text: string;
  option_a: string;
  option_b: string;
  option_c: string;
  option_d: string;
  difficulty: string;
  topic_tag: string;
  eliminator_hint?: string;
}

export interface MCQAttemptResponse {
  id: number;
  is_correct: boolean;
  marks_obtained: number;
  correct_option: string;
  explanation: string;
}

export interface MCQPerformance {
  total_attempted: number;
  correct_count: number;
  accuracy_percentage: number;
  total_marks_obtained: number;
  easy_accuracy: number;
  medium_accuracy: number;
  hard_accuracy: number;
  weak_areas: string[];
}

export const mcqAPI = {
  async generateMCQSet(topic: string, difficulty = 'medium', count = 10, subject = 'Prelims') {
    try {
      const res = await apiFetch('/api/v1/mcq/generate', {
        method: 'POST',
        body: JSON.stringify({ topic, difficulty, count, subject }),
      });
      if (!res.ok) throw new Error(`MCQ generation failed: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error generating MCQs:', err);
      throw err;
    }
  },

  async getMCQQuestion(questionId: number) {
    try {
      const res = await apiFetch(`/api/v1/mcq/${questionId}`);
      if (!res.ok) throw new Error(`Failed to fetch MCQ: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching MCQ question:', err);
      throw err;
    }
  },

  async submitMCQAnswer(
    questionId: number,
    selectedOption: string,
    timeTakenSeconds?: number,
    usedEliminator = false,
    wasFlagged = false
  ) {
    try {
      const res = await apiFetch('/api/v1/mcq/submit', {
        method: 'POST',
        body: JSON.stringify({
          question_id: questionId,
          selected_option: selectedOption,
          time_taken_seconds: timeTakenSeconds,
          used_eliminator: usedEliminator,
          was_flagged: wasFlagged,
        }),
      });
      if (!res.ok) throw new Error(`MCQ submission failed: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error submitting MCQ answer:', err);
      throw err;
    }
  },

  async getMCQPerformance() {
    try {
      const res = await apiFetch('/api/v1/mcq/performance/stats');
      if (!res.ok) throw new Error(`Failed to fetch MCQ performance: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching MCQ performance:', err);
      throw err;
    }
  },
};

// ═══════════════════════════════════════════════════════════════════════
// ANSWER WRITING API ENDPOINTS
// ═══════════════════════════════════════════════════════════════════════

export interface AnswerWritingQuestion {
  id: number;
  question_text: string;
  marks: number;
  time_limit_minutes: number;
  difficulty: string;
  paper: string;
  topic_tags: string[];
  syllabus_references: string[];
}

export interface AnswerWritingTemplate extends AnswerWritingQuestion {
  model_intro_points?: string[];
  model_body_structure?: string;
  model_conclusion?: string;
  key_dimensions?: string[];
}

export interface AnswerEvaluation {
  id: number;
  ai_score: number;
  band: string;
  intro_score?: number;
  body_score?: number;
  conclusion_score?: number;
  language_score?: number;
  examiner_comments?: string;
  missing_dimensions: string[];
  suggested_keywords: string[];
  improvement_suggestions: string[];
}

export interface AnswerPerformance {
  total_attempted: number;
  total_marks_obtained: number;
  average_score: number;
  average_band?: string;
  weak_dimensions: string[];
  common_mistakes: string[];
  improvement_areas: string[];
}

export const answerWritingAPI = {
  async getQuestions(paper?: string, difficulty?: string) {
    try {
      let url = '/api/v1/answer-writing/questions';
      const params = new URLSearchParams();
      if (paper) params.append('paper', paper);
      if (difficulty) params.append('difficulty', difficulty);
      if (params.toString()) url += `?${params.toString()}`;

      const res = await apiFetch(url);
      if (!res.ok) throw new Error(`Failed to fetch questions: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching answer writing questions:', err);
      throw err;
    }
  },

  async getQuestionTemplate(questionId: number) {
    try {
      const res = await apiFetch(`/api/v1/answer-writing/questions/${questionId}/template`);
      if (!res.ok) throw new Error(`Failed to fetch template: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching answer template:', err);
      throw err;
    }
  },

  async saveDraft(questionId: number, userAnswer: string, timeSpentSeconds?: number) {
    try {
      const res = await apiFetch('/api/v1/answer-writing/save-draft', {
        method: 'POST',
        body: JSON.stringify({
          question_id: questionId,
          user_answer: userAnswer,
          time_spent_seconds: timeSpentSeconds,
        }),
      });
      if (!res.ok) throw new Error(`Failed to save draft: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error saving draft:', err);
      throw err;
    }
  },

  async evaluateAnswer(questionId: number, userAnswer: string, marks?: number) {
    try {
      const res = await apiFetch('/api/v1/answer-writing/evaluate', {
        method: 'POST',
        body: JSON.stringify({
          question_id: questionId,
          user_answer: userAnswer,
          marks,
        }),
      });
      if (!res.ok) throw new Error(`Evaluation failed: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error evaluating answer:', err);
      throw err;
    }
  },

  async getPerformance() {
    try {
      const res = await apiFetch('/api/v1/answer-writing/performance');
      if (!res.ok) throw new Error(`Failed to fetch performance: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching answer writing performance:', err);
      throw err;
    }
  },
};

// ═══════════════════════════════════════════════════════════════════════
// REVISION/FLASHCARD API ENDPOINTS
// ═══════════════════════════════════════════════════════════════════════

export interface RevisionCard {
  id: number;
  topic: string;
  front: string;
  back: string;
  card_type: string;
  ease_factor: number;
  interval_days: number;
  repetitions: number;
  due_date: string;
  last_reviewed?: string;
}

export interface RevisionUpdate {
  quality: number; // 0-5
  time_taken_seconds: number;
}

export const revisionAPI = {
  async getCardsDue(limit = 20) {
    try {
      const res = await apiFetch(`/api/v1/revision/due?limit=${limit}`);
      if (!res.ok) throw new Error(`Failed to fetch due cards: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching due flashcards:', err);
      throw err;
    }
  },

  async updateCard(cardId: number, quality: number, timeTakenSeconds: number) {
    try {
      const res = await apiFetch(`/api/v1/revision/${cardId}/review`, {
        method: 'POST',
        body: JSON.stringify({
          quality,
          time_taken_seconds: timeTakenSeconds,
        }),
      });
      if (!res.ok) throw new Error(`Failed to update card: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error updating flashcard:', err);
      throw err;
    }
  },

  async getStats() {
    try {
      const res = await apiFetch('/api/v1/revision/stats');
      if (!res.ok) throw new Error(`Failed to fetch stats: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching revision stats:', err);
      throw err;
    }
  },
};

// ═══════════════════════════════════════════════════════════════════════
// PYQ API ENDPOINTS
// ═══════════════════════════════════════════════════════════════════════

export interface PYQQuestion {
  id: number;
  year: number;
  paper: string;
  question_text: string;
  answer_hint?: string;
  topic_tags: string[];
  difficulty: number;
  linked_syllabus_nodes: string[];
}

export const pyqAPI = {
  async getQuestions(paper?: string, difficulty?: number, year?: number) {
    try {
      let url = '/api/v1/pyq';
      const params = new URLSearchParams();
      if (paper) params.append('paper', paper);
      if (difficulty) params.append('difficulty', difficulty.toString());
      if (year) params.append('year', year.toString());
      if (params.toString()) url += `?${params.toString()}`;

      const res = await apiFetch(url);
      if (!res.ok) throw new Error(`Failed to fetch PYQ: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching PYQ questions:', err);
      throw err;
    }
  },

  async getQuestion(questionId: number) {
    try {
      const res = await apiFetch(`/api/v1/pyq/${questionId}`);
      if (!res.ok) throw new Error(`Failed to fetch question: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching PYQ question:', err);
      throw err;
    }
  },

  async submitAttempt(questionId: number, userAnswer: string) {
    try {
      const res = await apiFetch(`/api/v1/pyq/${questionId}/attempt`, {
        method: 'POST',
        body: JSON.stringify({ user_answer: userAnswer }),
      });
      if (!res.ok) throw new Error(`Failed to submit attempt: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error submitting PYQ attempt:', err);
      throw err;
    }
  },

  async getPerformance() {
    try {
      const res = await apiFetch('/api/v1/pyq/performance/stats');
      if (!res.ok) throw new Error(`Failed to fetch performance: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching PYQ performance:', err);
      throw err;
    }
  },
};

// ═══════════════════════════════════════════════════════════════════════
// USER/AUTH API ENDPOINTS
// ═══════════════════════════════════════════════════════════════════════

export interface UserProfile {
  id: number;
  name: string;
  email: string;
  created_at: string;
}

export interface UserStats {
  total_study_hours: number;
  current_level: number;
  current_xp: number;
  streak_days: number;
  badges_earned: number;
  total_badges: number;
}

export const userAPI = {
  async getProfile() {
    try {
      const res = await apiFetch('/api/v1/users/me');
      if (!res.ok) throw new Error(`Failed to fetch profile: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching user profile:', err);
      throw err;
    }
  },

  async getStats() {
    try {
      const res = await apiFetch('/api/v1/users/me/stats');
      if (!res.ok) throw new Error(`Failed to fetch stats: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching user stats:', err);
      throw err;
    }
  },
};

// ═══════════════════════════════════════════════════════════════════════
// GAMIFICATION API ENDPOINTS
// ═══════════════════════════════════════════════════════════════════════

export interface GamificationStats {
  level: number;
  current_xp: number;
  total_xp_for_level: number;
  next_level_xp: number;
  streak_days: number;
  badges: string[];
  total_badges: number;
}

export const gamificationAPI = {
  async getStats() {
    try {
      const res = await apiFetch('/api/v1/users/me/gamification');
      if (!res.ok) throw new Error(`Failed to fetch gamification stats: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching gamification stats:', err);
      throw err;
    }
  },

  async getBadges() {
    try {
      const res = await apiFetch('/api/v1/users/me/badges');
      if (!res.ok) throw new Error(`Failed to fetch badges: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching badges:', err);
      throw err;
    }
  },
};

// ═══════════════════════════════════════════════════════════════════════
// CURRENT AFFAIRS API ENDPOINTS
// ═══════════════════════════════════════════════════════════════════════

export interface CurrentAffair {
  id: number;
  title: string;
  description: string;
  category: string;
  importance: number;
  syllabus_papers: string[];
  linked_topics: string[];
  keywords: string[];
  published_date: string;
  source: string;
}

export interface CurrentAffairDetail extends CurrentAffair {
  key_points: string[];
}

export interface UserCANote {
  id: number;
  note_text: string;
  personal_tags: string[];
  created_at: string;
}

export const currentAffairsAPI = {
  async listAffairs(category?: string, importance?: number, limit = 20, offset = 0) {
    try {
      let url = '/api/v1/current-affairs';
      const params = new URLSearchParams();
      if (category) params.append('category', category);
      if (importance) params.append('importance', importance.toString());
      params.append('limit', limit.toString());
      params.append('offset', offset.toString());
      if (params.toString()) url += `?${params.toString()}`;

      const res = await apiFetch(url);
      if (!res.ok) throw new Error(`Failed to fetch current affairs: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching current affairs:', err);
      throw err;
    }
  },

  async getAffair(affairId: number) {
    try {
      const res = await apiFetch(`/api/v1/current-affairs/${affairId}`);
      if (!res.ok) throw new Error(`Failed to fetch affair: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching affair details:', err);
      throw err;
    }
  },

  async addNote(affairId: number, noteText: string, personalTags?: string[]) {
    try {
      const res = await apiFetch(`/api/v1/current-affairs/${affairId}/notes`, {
        method: 'POST',
        body: JSON.stringify({
          note_text: noteText,
          personal_tags: personalTags || [],
        }),
      });
      if (!res.ok) throw new Error(`Failed to add note: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error adding note:', err);
      throw err;
    }
  },

  async getNotes(affairId: number) {
    try {
      const res = await apiFetch(`/api/v1/current-affairs/${affairId}/notes`);
      if (!res.ok) throw new Error(`Failed to fetch notes: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching notes:', err);
      throw err;
    }
  },

  async deleteNote(affairId: number, noteId: number) {
    try {
      const res = await apiFetch(`/api/v1/current-affairs/${affairId}/notes/${noteId}`, {
        method: 'DELETE',
      });
      if (!res.ok) throw new Error(`Failed to delete note: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error deleting note:', err);
      throw err;
    }
  },
};

// ═══════════════════════════════════════════════════════════════════════
// MOCK TEST API ENDPOINTS
// ═══════════════════════════════════════════════════════════════════════

export interface MockTest {
  id: number;
  title: string;
  description: string;
  test_type: string;
  total_questions: number;
  total_marks: number;
  duration_minutes: number;
  difficulty: string;
  is_published: boolean;
}

export interface MockTestQuestion {
  id: number;
  question_number: number;
  question_text: string;
  option_a: string;
  option_b: string;
  option_c: string;
  option_d: string;
  marks: number;
  difficulty: string;
  topic_tags: string[];
}

export interface MockTestDetail extends MockTest {
  questions?: MockTestQuestion[];
}

export interface MockTestResult {
  attempt_id: number;
  test_id: number;
  title: string;
  total_marks: number;
  marks_obtained: number;
  accuracy_percentage: number;
  questions_correct: number;
  questions_attempted: number;
  duration_seconds: number;
  answers: Array<{
    question_id: number;
    selected_option: string | null;
    is_correct: boolean;
    marks_obtained: number;
    correct_option: string;
    explanation?: string;
  }>;
}

export const mockTestAPI = {
  async listTests(testType?: string, limit = 20, offset = 0) {
    try {
      let url = '/api/v1/mock-test';
      const params = new URLSearchParams();
      if (testType) params.append('test_type', testType);
      params.append('limit', limit.toString());
      params.append('offset', offset.toString());
      if (params.toString()) url += `?${params.toString()}`;

      const res = await apiFetch(url);
      if (!res.ok) throw new Error(`Failed to fetch tests: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching mock tests:', err);
      throw err;
    }
  },

  async getTest(testId: number) {
    try {
      const res = await apiFetch(`/api/v1/mock-test/${testId}`);
      if (!res.ok) throw new Error(`Failed to fetch test: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching mock test:', err);
      throw err;
    }
  },

  async startTest(testId: number) {
    try {
      const res = await apiFetch(`/api/v1/mock-test/${testId}/start`, {
        method: 'POST',
      });
      if (!res.ok) throw new Error(`Failed to start test: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error starting test:', err);
      throw err;
    }
  },

  async submitTest(testId: number, answers: Array<{ question_id: number; selected_option: string | null }>) {
    try {
      const res = await apiFetch(`/api/v1/mock-test/${testId}/submit`, {
        method: 'POST',
        body: JSON.stringify({ answers }),
      });
      if (!res.ok) throw new Error(`Failed to submit test: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error submitting test:', err);
      throw err;
    }
  },

  async getTestHistory(testId: number) {
    try {
      const res = await apiFetch(`/api/v1/mock-test/${testId}/history`);
      if (!res.ok) throw new Error(`Failed to fetch history: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching test history:', err);
      throw err;
    }
  },
};

// ═══════════════════════════════════════════════════════════════════════
// KNOWLEDGE GRAPH API ENDPOINTS
// ═══════════════════════════════════════════════════════════════════════

export interface KnowledgeTopic {
  id: number;
  name: string;
  description: string;
  category: string;
  gs_papers: string[];
  prelims_relevant: boolean;
  flashcard_count: number;
  pyq_count: number;
  avg_accuracy: number;
  users_studying: number;
}

export interface KnowledgeTopicDetail extends KnowledgeTopic {
  related_topic_ids: number[];
}

export interface UserTopicProgress {
  topic_id: number;
  topic_name: string;
  status: 'not_started' | 'in_progress' | 'mastered';
  completion_percentage: number;
  flashcards_learned: number;
  flashcards_mastered: number;
  pyq_attempted: number;
  pyq_correct: number;
  overall_accuracy: number;
  last_studied_at?: string;
}

export interface TopicNode {
  id: number;
  name: string;
  category: string;
  related_ids: number[];
  user_progress?: UserTopicProgress;
}

export const knowledgeGraphAPI = {
  async listTopics(category?: string, prelimsOnly = false, limit = 50, offset = 0) {
    try {
      let url = '/api/v1/knowledge-graph';
      const params = new URLSearchParams();
      if (category) params.append('category', category);
      if (prelimsOnly) params.append('prelims_only', 'true');
      params.append('limit', limit.toString());
      params.append('offset', offset.toString());
      if (params.toString()) url += `?${params.toString()}`;

      const res = await apiFetch(url);
      if (!res.ok) throw new Error(`Failed to fetch topics: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching knowledge topics:', err);
      throw err;
    }
  },

  async getTopic(topicId: number) {
    try {
      const res = await apiFetch(`/api/v1/knowledge-graph/${topicId}`);
      if (!res.ok) throw new Error(`Failed to fetch topic: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching knowledge topic:', err);
      throw err;
    }
  },

  async getRelatedTopics(topicId: number) {
    try {
      const res = await apiFetch(`/api/v1/knowledge-graph/${topicId}/related`);
      if (!res.ok) throw new Error(`Failed to fetch related topics: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching related topics:', err);
      throw err;
    }
  },

  async getTopicProgress(topicId: number) {
    try {
      const res = await apiFetch(`/api/v1/knowledge-graph/${topicId}/progress`);
      if (!res.ok) throw new Error(`Failed to fetch topic progress: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching topic progress:', err);
      throw err;
    }
  },

  async getTopicGraphNode(topicId: number) {
    try {
      const res = await apiFetch(`/api/v1/knowledge-graph/${topicId}/graph`);
      if (!res.ok) throw new Error(`Failed to fetch graph node: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching topic graph node:', err);
      throw err;
    }
  },

  async getLearningPaths(status?: string, limit = 50, offset = 0) {
    try {
      let url = '/api/v1/knowledge-graph/user/learning-paths';
      const params = new URLSearchParams();
      if (status) params.append('status', status);
      params.append('limit', limit.toString());
      params.append('offset', offset.toString());
      if (params.toString()) url += `?${params.toString()}`;

      const res = await apiFetch(url);
      if (!res.ok) throw new Error(`Failed to fetch learning paths: ${res.status}`);
      return await res.json();
    } catch (err) {
      console.error('Error fetching learning paths:', err);
      throw err;
    }
  },
};

export default {
  mcq: mcqAPI,
  answerWriting: answerWritingAPI,
  revision: revisionAPI,
  pyq: pyqAPI,
  user: userAPI,
  gamification: gamificationAPI,
  currentAffairs: currentAffairsAPI,
  mockTest: mockTestAPI,
  knowledgeGraph: knowledgeGraphAPI,
};
