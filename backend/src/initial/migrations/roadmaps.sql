INSERT INTO roadmaps (id, name, difficulty)
VALUES
(1, 'базовые понятия', 'beginners'),
(2, 'сетевые протоколы', 'easy'),
(3, 'базы данных', 'medium'),
(4, 'защита операционных систем', 'hard')
ON CONFLICT (id) DO UPDATE SET name = excluded.name, difficulty = excluded.difficulty;
