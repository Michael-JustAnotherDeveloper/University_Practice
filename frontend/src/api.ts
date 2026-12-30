export type UserProfile =
  | {
      authorized: true;
      login: string;
      exp_points: number;
      created_at: string;
    }
  | {
      authorized: false;
      login: null;
      exp_points: null;
      created_at: null;
    };

export type ArticleCard = {
  id: number;
  time_of_reading_minutes: number;
  title: string;
};

export type Article = ArticleCard & {
  presigned_url: string;
};

export type Roadmap = {
  rid: number;
  name: string;
  difficulty: string;
};

export type LevelPreview = {
  lid: number;
  level_num: number;
  title: string;
};

export type LevelCard = LevelPreview & {
  rid: number;
  cost: number;
  reward: number;
};

export type RoadmapPreview = {
  name: string;
  difficulty: string;
  levels: LevelPreview[];
};

export type RoadmapMap = Record<string, RoadmapPreview>;

export type BeatStatus = 'locked' | 'unlocked' | 'passed';

export type UserLevel = LevelCard & {
  beat_status: BeatStatus;
};

export type Level = LevelCard & {
  task: string;
  description: string;
};

export type AnswerResult = {
  correct_percentage: number;
  is_correct: boolean;
};

export type BuyLevelResult = {
  lid: number;
  beat_status: 'passed';
  exp_points: number;
};

export type RatingEntry = {
  login: string;
  exp_points: number;
};

export type AboutInfo = {
  developer: string;
  feedback: string;
  license: string;
};

export type SignInPayload = {
  login: string;
  password: string;
};

export type SignUpPayload = SignInPayload & {
  confirm_password: string;
  age: number | null;
};

export type DeleteAccountPayload = SignInPayload & {
  confirm_msg: string;
};

export type MessageResponse = {
  message: string;
};

type ApiRequestInit = RequestInit & {
  skipAuthRedirect?: boolean;
};

export class ApiError extends Error {
  readonly status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

let authRedirectPending = false;

function redirectToLogin() {
  if (authRedirectPending || window.location.pathname === '/login') return;
  authRedirectPending = true;
  const next = `${window.location.pathname}${window.location.search}${window.location.hash}`;
  window.location.assign(`/login?next=${encodeURIComponent(next)}`);
}

function errorMessage(payload: unknown, status: number): string {
  if (
    typeof payload === 'object' &&
    payload !== null &&
    'detail' in payload &&
    typeof payload.detail === 'string'
  ) {
    return payload.detail;
  }

  return `Ошибка запроса: ${status}`;
}

export async function apiRequest<T>(
  path: string,
  options: ApiRequestInit = {},
): Promise<T> {
  const { skipAuthRedirect = false, ...init } = options;
  if (!path.startsWith('/api/')) {
    throw new Error('Путь API должен начинаться с /api/');
  }

  const headers = new Headers(init.headers);
  if (init.body && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  const response = await fetch(path, {
    ...init,
    credentials: 'same-origin',
    headers,
  });
  const payload: unknown =
    response.status === 204 ? null : await response.json().catch(() => null);

  if (!response.ok) {
    if (!skipAuthRedirect && (response.status === 401 || response.status === 403)) {
      redirectToLogin();
    }
    throw new ApiError(errorMessage(payload, response.status), response.status);
  }

  return payload as T;
}

export function getPublicProfile(signal?: AbortSignal): Promise<UserProfile> {
  return apiRequest<UserProfile>('/api/public/profile', { signal, skipAuthRedirect: true });
}

export function getLatestArticles(signal?: AbortSignal): Promise<ArticleCard[]> {
  return apiRequest<ArticleCard[]>('/api/public/latest_article_cards', { signal, skipAuthRedirect: true });
}

export function searchArticles(query: string, signal?: AbortSignal): Promise<ArticleCard[]> {
  const search = new URLSearchParams({ q: query });
  return apiRequest<ArticleCard[]>(`/api/public/search_articles?${search}`, { signal, skipAuthRedirect: true });
}

export function getArticle(id: number, signal?: AbortSignal): Promise<Article> {
  const query = new URLSearchParams({ id: String(id) });
  return apiRequest<Article>(`/api/public/read_article?${query}`, {
    signal,
    skipAuthRedirect: true,
  });
}

export function getRoadmaps(signal?: AbortSignal): Promise<Roadmap[]> {
  return apiRequest<Roadmap[]>('/api/public/roadmaps', { signal, skipAuthRedirect: true });
}

export function getRoadmapMap(signal?: AbortSignal): Promise<RoadmapMap> {
  return apiRequest<RoadmapMap>('/api/public/show_map', { signal, skipAuthRedirect: true });
}

export function getUserLevels(signal?: AbortSignal): Promise<UserLevel[]> {
  return apiRequest<UserLevel[]>('/api/progress/levels', { signal });
}

export function getLevel(lid: number, signal?: AbortSignal): Promise<Level> {
  const query = new URLSearchParams({ lid: String(lid) });
  return apiRequest<Level>(`/api/progress/level?${query}`, { signal });
}

export function checkSolution(lid: number, answer: string): Promise<AnswerResult> {
  return apiRequest<AnswerResult>('/api/progress/check_solution', {
    method: 'POST',
    body: JSON.stringify({ lid, answer }),
  });
}

export function buyLevel(lid: number): Promise<BuyLevelResult> {
  return apiRequest<BuyLevelResult>('/api/progress/buy_level', {
    method: 'POST',
    body: JSON.stringify({ lid }),
  });
}

export function getRating(signal?: AbortSignal): Promise<RatingEntry[]> {
  return apiRequest<RatingEntry[]>('/api/public/rating', { signal, skipAuthRedirect: true });
}

export function getAbout(signal?: AbortSignal): Promise<AboutInfo> {
  return apiRequest<AboutInfo>('/api/public/about', { signal, skipAuthRedirect: true });
}

export function signIn(payload: SignInPayload): Promise<MessageResponse> {
  return apiRequest<MessageResponse>('/api/account/signin', {
    method: 'POST',
    body: JSON.stringify(payload),
    skipAuthRedirect: true,
  });
}

export function signUp(payload: SignUpPayload): Promise<MessageResponse> {
  return apiRequest<MessageResponse>('/api/account/signup', {
    method: 'POST',
    body: JSON.stringify(payload),
    skipAuthRedirect: true,
  });
}

export function logout(): Promise<MessageResponse> {
  return apiRequest<MessageResponse>('/api/account/logout', {
    method: 'POST',
    skipAuthRedirect: true,
  });
}

export function deleteAccount(payload: DeleteAccountPayload): Promise<MessageResponse> {
  return apiRequest<MessageResponse>('/api/account/delete_account', {
    method: 'POST',
    body: JSON.stringify(payload),
    skipAuthRedirect: true,
  });
}
