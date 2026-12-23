-- Seed roadmaps (8 learning branches)
-- Seed table roadmaps (idempotent: ON CONFLICT (id) DO NOTHING)

INSERT INTO roadmaps (id, name, difficulty)
VALUES
(1, 'цифровая гигиена', 'easy'),
(2, 'linux', 'beginners'),
(3, 'docker', 'medium'),
(4, 'сети', 'beginners'),
(5, 'облака', 'medium'),
(6, 'kubernetes', 'hard'),
(7, 'базы данных', 'medium'),
(8, 'криптография', 'medium')
ON CONFLICT (id) DO NOTHING;
