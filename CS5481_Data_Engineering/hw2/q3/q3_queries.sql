-- ============================================================================
-- CS5481 Assignment 2 - Question 3
-- SQL dialect: SQLite 3.54.0
-- Note: DATE values are stored as 'YYYY-MM-DD' text (SQLite has no native date
-- type); lexicographic order equals chronological order.
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS Attempts;
DROP TABLE IF EXISTS Challenges;
DROP TABLE IF EXISTS Participants;

CREATE TABLE Participants (
    participant_id INT PRIMARY KEY,
    name           VARCHAR(50) NOT NULL,
    email          VARCHAR(100) NOT NULL
);

CREATE TABLE Challenges (
    challenge_id INT PRIMARY KEY,
    title        VARCHAR(100) NOT NULL,
    prize        INT NOT NULL CHECK (prize >= 0)
);

CREATE TABLE Attempts (
    attempt_id     INT PRIMARY KEY,
    participant_id INT NOT NULL REFERENCES Participants(participant_id),
    challenge_id   INT NOT NULL REFERENCES Challenges(challenge_id),
    score          INT NOT NULL CHECK (score BETWEEN 0 AND 100),
    attempt_date   DATE NOT NULL
);

-- ---------------------------------------------------------------------------
-- Test data: 8 participants entered (1-8), 12 never entered (9-20).
-- 5 challenges: C1 has 5 participants, C2 has 2, C3 has 3, C4 has 1, C5 has 0.
-- ---------------------------------------------------------------------------
INSERT INTO Participants VALUES
 (1,'Alice','alice@uni.edu.hk'),   (2,'Bob','bob@uni.edu.hk'),
 (3,'Carol','carol@uni.edu.hk'),   (4,'David','david@uni.edu.hk'),
 (5,'Eve','eve@uni.edu.hk'),       (6,'Frank','frank@uni.edu.hk'),
 (7,'Grace','grace@uni.edu.hk'),   (8,'Heidi','heidi@uni.edu.hk'),
 (9,'Ivan','ivan@uni.edu.hk'),     (10,'Judy','judy@uni.edu.hk'),
 (11,'Ken','ken@uni.edu.hk'),      (12,'Lily','lily@uni.edu.hk'),
 (13,'Mona','mona@uni.edu.hk'),    (14,'Nina','nina@uni.edu.hk'),
 (15,'Oscar','oscar@uni.edu.hk'),  (16,'Peggy','peggy@uni.edu.hk'),
 (17,'Quinn','quinn@uni.edu.hk'),  (18,'Rita','rita@uni.edu.hk'),
 (19,'Sam','sam@uni.edu.hk'),      (20,'Tina','tina@uni.edu.hk');

INSERT INTO Challenges VALUES
 (1,'Data Cleaning Sprint',1000),
 (2,'Streaming Pipeline',800),
 (3,'Query Optimisation',1200),
 (4,'Index Design',600),
 (5,'LLM Data Prep',900);          -- C5: nobody entered

INSERT INTO Attempts VALUES
 -- C1: 5 participants (>3, only the top 3 are paid)
 (1, 1, 1, 80, '2026-09-10'),
 (2, 1, 1, 90, '2026-09-20'),      -- p1 best = 90
 (3, 2, 1, 85, '2026-09-11'),
 (4, 3, 1, 70, '2026-09-12'),
 (5, 4, 1, 50, '2026-09-15'),      -- also the only C1 attempt on 09-15
 (6, 5, 1, 60, '2026-09-13'),
 -- C2: 2 participants (<3, everyone is paid); 09-15 has a 70-70 tie, attempt 7 < 8
 (7, 6, 2, 70, '2026-09-15'),
 (8, 7, 2, 70, '2026-09-15'),
 (9, 6, 2, 65, '2026-09-02'),
 (10, 7, 2, 88, '2026-09-03'),
 -- C3: 3 participants (exactly 3, everyone is paid);
 -- p8's overall best (95) is on 09-01, which part (c) must ignore
 (11, 1, 3, 60, '2026-09-15'),     -- p1 scored only 60 that day
 (12, 2, 3, 90, '2026-09-05'),
 (13, 8, 3, 75, '2026-09-15'),     -- highest score of the day for C3
 (14, 8, 3, 95, '2026-09-01'),     -- * (c) must filter by date first
 -- C4: 1 participant (<3, everyone is paid)
 (15, 3, 4, 40, '2026-09-08');
-- C5: no attempts

-- ============================================================================
-- === (a)
-- Number of distinct challenges entered, for participants above the average
-- over ALL registered participants (including those with zero entries)
-- ============================================================================
SELECT p.participant_id,
       p.name,
       COUNT(DISTINCT a.challenge_id) AS n_challenges
FROM Participants AS p
LEFT JOIN Attempts AS a ON a.participant_id = p.participant_id
GROUP BY p.participant_id, p.name
HAVING COUNT(DISTINCT a.challenge_id) > (
           SELECT AVG(cnt)
           FROM (SELECT COUNT(DISTINCT a2.challenge_id) AS cnt
                 FROM Participants AS p2
                 LEFT JOIN Attempts AS a2 ON a2.participant_id = p2.participant_id
                 GROUP BY p2.participant_id)
       )
ORDER BY n_challenges DESC, p.participant_id ASC;

-- ============================================================================
-- === (b)
-- Total prize paid per challenge (including challenges with no attempts -> 0)
-- Take each participant's best attempt, rank by (score DESC, attempt_id ASC),
-- and pay the first three distinct participants.
-- ============================================================================
WITH best AS (
    SELECT a.challenge_id, a.participant_id, a.score, a.attempt_id
    FROM Attempts AS a
    WHERE NOT EXISTS (
              SELECT 1 FROM Attempts AS b
              WHERE b.participant_id = a.participant_id
                AND b.challenge_id   = a.challenge_id
                AND (b.score > a.score
                     OR (b.score = a.score AND b.attempt_id < a.attempt_id))
          )
),
ranked AS (
    SELECT b1.challenge_id,
           b1.participant_id,
           (SELECT COUNT(*)
            FROM best AS b2
            WHERE b2.challenge_id = b1.challenge_id
              AND (b2.score > b1.score
                   OR (b2.score = b1.score AND b2.attempt_id < b1.attempt_id))
           ) + 1 AS rnk
    FROM best AS b1
)
SELECT c.challenge_id,
       c.title,
       COALESCE(SUM(CASE WHEN r.rnk <= 3 THEN c.prize END), 0) AS total_prize
FROM Challenges AS c
LEFT JOIN ranked AS r ON r.challenge_id = c.challenge_id
GROUP BY c.challenge_id, c.title, c.prize
ORDER BY c.challenge_id ASC;

-- ============================================================================
-- === (c)
-- Highest-scoring attempt on 2026-09-15 for each challenge
-- (ties broken by the smallest attempt_id).
-- Filter by date FIRST, then take the maximum. Nested subqueries only,
-- no window functions.
-- ============================================================================
SELECT a.attempt_id,
       a.participant_id,
       p.name,
       a.score
FROM Attempts AS a
JOIN Participants AS p ON p.participant_id = a.participant_id
WHERE a.attempt_date = '2026-09-15'
  AND NOT EXISTS (
          SELECT 1 FROM Attempts AS b
          WHERE b.challenge_id = a.challenge_id
            AND b.attempt_date = '2026-09-15'
            AND (b.score > a.score
                 OR (b.score = a.score AND b.attempt_id < a.attempt_id))
      )
ORDER BY a.challenge_id ASC;

-- ============================================================================
-- === (d)
-- For participants with at least one attempt: total score, number of
-- challenges and average score per challenge (best score per challenge only;
-- decimal average).
-- ============================================================================
WITH best AS (
    SELECT a.challenge_id, a.participant_id, a.score, a.attempt_id
    FROM Attempts AS a
    WHERE NOT EXISTS (
              SELECT 1 FROM Attempts AS b
              WHERE b.participant_id = a.participant_id
                AND b.challenge_id   = a.challenge_id
                AND (b.score > a.score
                     OR (b.score = a.score AND b.attempt_id < a.attempt_id))
          )
)
SELECT p.participant_id,
       p.name,
       SUM(b.score)                    AS total_score,
       COUNT(*)                        AS n_challenges,
       ROUND(1.0 * SUM(b.score) / COUNT(*), 2) AS avg_score
FROM Participants AS p
JOIN best AS b ON b.participant_id = p.participant_id
GROUP BY p.participant_id, p.name
ORDER BY total_score DESC, p.participant_id ASC;

-- ============================================================================
-- === (e)
-- Participants who never submitted any attempt
-- ============================================================================
SELECT p.participant_id,
       p.name,
       p.email
FROM Participants AS p
WHERE NOT EXISTS (
          SELECT 1 FROM Attempts AS a
          WHERE a.participant_id = p.participant_id
      )
ORDER BY p.participant_id ASC;
