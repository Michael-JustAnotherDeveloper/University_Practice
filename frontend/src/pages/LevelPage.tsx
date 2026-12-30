import { useCallback, useState } from 'react';
import type { FormEvent } from 'react';
import { Link, Navigate, useParams } from 'react-router-dom';
import {
  ApiError,
  buyLevel,
  checkSolution,
  getLevel,
  getPublicProfile,
  getUserLevels,
} from '../api';
import type { BeatStatus, Level } from '../api';
import { LightRays } from '../components/level/LightRays';
import { LevelStatusIcon } from '../components/roadmaps/LevelStatusIcon';
import { ResourceState } from '../components/ResourceState';
import { useApiResource } from '../hooks/useApiResource';
import { formatPoints } from '../utils/formatPoints';

type OpenStatus = Exclude<BeatStatus, 'locked'>;

type LevelData =
  | { kind: 'guest' }
  | { kind: 'locked' }
  | {
      kind: 'ready';
      level: Level;
      status: OpenStatus;
      expPoints: number;
    };

function answerWords(answer: string): string[] {
  return answer.toLocaleLowerCase('ru').match(/[\p{L}\p{N}_]+/gu) ?? [];
}

function normalizedText(text: string): string {
  return text.toLocaleLowerCase('ru').replace(/\s+/g, ' ').trim().replace(/^[?.! ]+|[?.! ]+$/g, '');
}

function validateAnswer(answer: string, task: string): string {
  const trimmed = answer.trim();
  if (!trimmed) return 'Введите ответ.';
  if (trimmed.length > 512) return 'Ответ должен содержать не более 512 символов.';
  if (normalizedText(trimmed) === normalizedText(task)) {
    return 'Ответ не должен повторять текст задания.';
  }

  const words = answerWords(trimmed);
  if (words.length <= 5) return 'Ответ должен содержать не меньше 6 слов.';
  const frequencies = new Map<string, number>();
  for (const word of words) frequencies.set(word, (frequencies.get(word) ?? 0) + 1);
  if (Math.max(...frequencies.values()) > 3) {
    return 'Одно слово не должно повторяться больше 3 раз.';
  }
  return '';
}

function answerErrorMessage(error: unknown): string {
  if (error instanceof ApiError && error.status === 409) {
    return 'Этот уровень сейчас недоступен для прохождения. Обновите страницу и проверьте его статус.';
  }
  return 'Не удалось проверить ответ. Проверьте соединение и повторите попытку.';
}

function purchaseErrorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 402) return 'Недостаточно очков для покупки прохода.';
    if (error.status === 409) return 'Сейчас этот проход нельзя купить. Обновите страницу и проверьте статус уровня.';
  }
  return 'Не удалось купить проход. Проверьте соединение и повторите попытку.';
}

function refreshProfile() {
  window.dispatchEvent(new Event('profile-refresh'));
}

type LevelContentProps = {
  level: Level;
  initialStatus: OpenStatus;
  initialExpPoints: number;
};

function LevelContent({ level, initialStatus, initialExpPoints }: LevelContentProps) {
  const [status, setStatus] = useState(initialStatus);
  const [expPoints, setExpPoints] = useState(initialExpPoints);
  const [answer, setAnswer] = useState('');
  const [answerBusy, setAnswerBusy] = useState(false);
  const [answerError, setAnswerError] = useState('');
  const [answerResult, setAnswerResult] = useState<boolean | null>(null);
  const [purchaseOpen, setPurchaseOpen] = useState(false);
  const [purchaseBusy, setPurchaseBusy] = useState(false);
  const [purchaseError, setPurchaseError] = useState('');
  const wordCount = answerWords(answer).length;

  const runAnswerCheck = async () => {
    setAnswerBusy(true);
    setAnswerError('');
    setAnswerResult(null);
    try {
      const result = await checkSolution(level.lid, answer.trim());
      setAnswerResult(result.is_correct);
      if (result.is_correct) {
        setStatus('passed');
        setExpPoints((points) => points + level.reward);
        refreshProfile();
      }
    } catch (error) {
      setAnswerError(answerErrorMessage(error));
    } finally {
      setAnswerBusy(false);
    }
  };

  const submitAnswer = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const validationError = validateAnswer(answer, level.task);
    setAnswerError(validationError);
    setAnswerResult(null);
    if (!validationError) void runAnswerCheck();
  };

  const runPurchase = async () => {
    setPurchaseBusy(true);
    setPurchaseError('');
    try {
      const result = await buyLevel(level.lid);
      setExpPoints(result.exp_points);
      setStatus('passed');
      setPurchaseOpen(false);
      setAnswerResult(null);
      refreshProfile();
    } catch (error) {
      setPurchaseError(purchaseErrorMessage(error));
    } finally {
      setPurchaseBusy(false);
    }
  };

  return (
    <div className="level-panel">
      <Link className="level-back-link" to={`/roadmaps/${level.rid}`}>← Вернуться к ветке</Link>
      <p className="eyebrow">Уровень {String(level.level_num).padStart(2, '0')}</p>
      <h1>{level.title}</h1>
      <dl className="level-meta">
        <div>
          <dt>Баланс</dt>
          <dd>{formatPoints(expPoints)}</dd>
        </div>
        <div>
          <dt>Награда</dt>
          <dd>{formatPoints(level.reward)}</dd>
        </div>
        <div>
          <dt>Цена прохода</dt>
          <dd>{formatPoints(level.cost)}</dd>
        </div>
      </dl>
      <section className="level-task" aria-labelledby="level-task-title">
        <h2 id="level-task-title">Задание</h2>
        <p className="level-task-text">{level.task}</p>
        <p className="level-description">{level.description}</p>
      </section>

      {status === 'passed' ? (
        <div className="level-completed" role="status">
          <LevelStatusIcon status="passed" />
          <div>
            <strong>{answerResult ? 'Верно. Уровень пройден.' : 'Уровень пройден.'}</strong>
            <p>Ответ и покупка прохода для этого уровня больше недоступны.</p>
          </div>
        </div>
      ) : (
        <>
          {answerResult === false ? (
            <div className="answer-result answer-wrong" role="status">
              <strong>Неверно.</strong> Перечитайте задание и измените ответ.
            </div>
          ) : null}
          <form className="answer-form" onSubmit={submitAnswer} noValidate>
            <div className="answer-label-row">
              <label htmlFor="level-answer">Ваш ответ</label>
              <span className={answer.length >= 512 ? 'answer-counter at-limit' : 'answer-counter'}>
                {answer.length} / 512 символов
              </span>
            </div>
            <textarea
              id="level-answer"
              value={answer}
              maxLength={512}
              rows={8}
              required
              aria-describedby="answer-hints"
              onChange={(event) => {
                setAnswer(event.target.value);
                setAnswerError('');
                setAnswerResult(null);
              }}
            />
            <ul className="answer-hints" id="answer-hints">
              <li>Не меньше 6 слов. Сейчас: {wordCount}.</li>
              <li>Одно слово может повторяться не более 3 раз.</li>
              <li>Ответ не должен повторять текст задания.</li>
            </ul>
            {answerError ? (
              <div className="form-error action-error" role="alert">
                <p>{answerError}</p>
                {answerError.startsWith('Не удалось') || answerError.startsWith('Этот уровень') ? (
                  <button className="button button-secondary" type="button" onClick={() => void runAnswerCheck()}>
                    Повторить
                  </button>
                ) : null}
              </div>
            ) : null}
            <button className="button button-primary" type="submit" disabled={answerBusy || purchaseBusy}>
              {answerBusy ? 'Проверяем…' : 'Проверить ответ'}
            </button>
          </form>

          <section className="level-purchase" aria-labelledby="purchase-title">
            <h2 id="purchase-title">Проход без ответа</h2>
            <p>Награда за самостоятельное решение при покупке не начисляется.</p>
            {!purchaseOpen ? (
              <button
                className="button button-secondary"
                type="button"
                disabled={answerBusy || purchaseBusy}
                onClick={() => {
                  setPurchaseOpen(true);
                  setPurchaseError('');
                }}
              >
                Купить проход за {formatPoints(level.cost)}
              </button>
            ) : (
              <div className="purchase-confirmation">
                <p>
                  Подтвердите покупку: будет списано {formatPoints(level.cost)}. Уровень станет пройденным.
                </p>
                <div className="page-actions">
                  <button
                    className="button button-primary"
                    type="button"
                    disabled={purchaseBusy || answerBusy}
                    onClick={() => void runPurchase()}
                  >
                    {purchaseBusy ? 'Покупаем…' : 'Подтвердить покупку'}
                  </button>
                  <button
                    className="button button-secondary"
                    type="button"
                    disabled={purchaseBusy}
                    onClick={() => {
                      setPurchaseOpen(false);
                      setPurchaseError('');
                    }}
                  >
                    Отмена
                  </button>
                </div>
              </div>
            )}
            {purchaseError ? (
              <div className="form-error action-error" role="alert">
                <p>{purchaseError}</p>
                <button className="button button-secondary" type="button" onClick={() => void runPurchase()}>
                  Повторить
                </button>
              </div>
            ) : null}
          </section>
        </>
      )}
    </div>
  );
}

export function LevelPage() {
  const { lid } = useParams();
  const parsedLid = lid && /^\d+$/.test(lid) ? Number(lid) : null;
  const validLid = parsedLid && parsedLid > 0 ? parsedLid : null;
  const request = useCallback(async (signal: AbortSignal): Promise<LevelData> => {
    if (!validLid) throw new Error('Некорректный идентификатор уровня');
    const profile = await getPublicProfile(signal);
    if (!profile.authorized) return { kind: 'guest' };

    const levels = await getUserLevels(signal);
    const levelStatus = levels.find((level) => level.lid === validLid)?.beat_status;
    if (levelStatus === 'locked') return { kind: 'locked' };

    const level = await getLevel(validLid, signal);
    return {
      kind: 'ready',
      level,
      status: levelStatus === 'passed' ? 'passed' : 'unlocked',
      expPoints: profile.exp_points,
    };
  }, [validLid]);
  const { state, retry } = useApiResource(request, validLid !== null);

  return (
    <section className="level-page" aria-label="Страница уровня">
      <LightRays />
      {!validLid ? (
        <div className="level-panel level-state-panel">
          <h1>Уровень не найден</h1>
          <Link className="button button-secondary" to="/roadmaps">Вернуться к карте</Link>
        </div>
      ) : (
        <ResourceState
          state={state}
          loadingText="Загружаем уровень…"
          emptyText=""
          errorText="Не удалось загрузить уровень."
          isEmpty={() => false}
          onRetry={retry}
        >
          {(data) => {
            if (data.kind === 'guest') {
              return <Navigate replace to={`/login?next=${encodeURIComponent(`/levels/${validLid}`)}`} />;
            }
            if (data.kind === 'locked') {
              return (
                <div className="level-panel level-state-panel">
                  <p className="eyebrow">Доступ ограничен</p>
                  <h1>Уровень закрыт</h1>
                  <p>Сначала пройдите предыдущий уровень этой ветки. Задание закрытого уровня недоступно.</p>
                  <Link className="button button-primary" to="/roadmaps">Вернуться к карте</Link>
                </div>
              );
            }
            return (
              <LevelContent
                level={data.level}
                initialStatus={data.status}
                initialExpPoints={data.expPoints}
              />
            );
          }}
        </ResourceState>
      )}
    </section>
  );
}
