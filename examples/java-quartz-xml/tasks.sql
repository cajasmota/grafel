-- Literal schedule rows for another table, with registry names.
CREATE TABLE task_timers (
    Name VARCHAR(128),
    When VARCHAR(64),
    RepeatEvery BIGINT,
    HandlerMethod VARCHAR(64)
);

INSERT INTO task_timers (Name, When, HandlerMethod) VALUES ('NightlyShop', '0 0 1 * * *', 'run');
INSERT INTO task_timers (Name, When) VALUES ('PollAlias', '0 0 2 * * *');
INSERT INTO task_timers (Name, RepeatEvery) VALUES ('PollAlias', 75000);
INSERT INTO task_timers (Name, When) VALUES ('MissingMethod', '0 0 3 * * *');
INSERT INTO task_timers (Name, When) VALUES ('AmbiguousAlias', '0 0 4 * * *');
INSERT INTO task_timers (Name, When) VALUES ('PlainAlias', '0 0 5 * * *');
INSERT INTO task_timers (Name, When) VALUES ('UnknownClassJob', '0 0 6 * * *');
INSERT INTO task_timers (Name, When) VALUES ('ReportJob', '0 0 7 * * *');
INSERT INTO task_timers (Name, When, HandlerMethod) VALUES ('NightlyShop', 'every day at 5 please now', 'run');
INSERT INTO task_timers (Name, When, HandlerMethod) VALUES ('NightlyShop', '0 0 74 * * *', 'run');
INSERT INTO task_timers (Name, When, HandlerMethod) VALUES ('NightlyShop', '30 59 23 31 12 7 2025', 'run');
