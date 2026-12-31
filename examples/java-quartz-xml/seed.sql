-- Seed rows for scheduled jobs.
CREATE TABLE Project_Job_Schedule (
    JobName VARCHAR(128) PRIMARY KEY,
    CronExpression VARCHAR(64),
    IntervalValue BIGINT
);

INSERT INTO Project_Job_Schedule (JobName, CronExpression) VALUES ('CleanupJob', '0 0 3 * * *');
INSERT INTO Project_Job_Schedule (JobName, IntervalValue) VALUES ('CleanupJob', 120000);
INSERT INTO Project_Job_Schedule (JobName, CronExpression) VALUES (jobName, '0 0 5 * * *');
INSERT INTO Project_Job_Schedule (JobName, CronExpression) VALUES ('CleanupJob', '${job.cron}');
INSERT INTO Project_Job_Schedule (JobName, CronExpression) VALUES ('${job.name}', '0 0 5 * * *');
INSERT INTO Other_Jobs (JobName, CronExpression) VALUES ('CleanupJob', '0 0 6 * * *');
-- INSERT INTO Project_Job_Schedule (JobName, CronExpression) VALUES ('CleanupJob', '0 0 7 * * *');
CREATE TABLE Custom_Scheduled_Jobs (
    JobName VARCHAR(128) PRIMARY KEY,
    CronExpression VARCHAR(64)
);
INSERT INTO Custom_Scheduled_Jobs (JobName, CronExpression) VALUES ('PollJob', '0 0 10 * * *');
INSERT INTO Project_Job_Schedule (JobName, CronExpression) VALUES ('CleanupJob', 'not a real cron schedule value');
INSERT INTO Ignored_Scheduled_Jobs (JobName, CronExpression) VALUES ('ReportJob', '0 0 11 * * *');
INSERT INTO Project_Job_Schedule (JobName, CronExpression) VALUES ('NightlyShop', '0 0 2 * * *');
INSERT INTO Project_Job_Schedule (JobName, CronExpression) VALUES ('UnknownJobName', '0 0 13 * * *');
INSERT INTO Project_Job_Schedule (JobName, CronExpression) VALUES ('MissingMethod', '0 0 12 * * *');
INSERT INTO Project_Job_Schedule (JobName, CronExpression) VALUES ('UnknownClassJob', '0 0 14 * * *');
INSERT INTO Project_Job_Schedule (JobName, CronExpression) VALUES ('ReportJob', '0 0 40 * * *');
