-- Literal schedule rows for a jobs table.
CREATE TABLE job_rows (
    JobName VARCHAR(128) PRIMARY KEY,
    CronExpression VARCHAR(64),
    IntervalValue BIGINT,
    Method VARCHAR(64)
);

INSERT INTO job_rows (JobName, CronExpression) VALUES ('CleanupJob', '0 0 3 * * *');
INSERT INTO job_rows (JobName, IntervalValue) VALUES ('CleanupJob', 120000);
INSERT INTO job_rows (JobName, CronExpression) VALUES (jobName, '0 0 5 * * *');
INSERT INTO job_rows (JobName, CronExpression) VALUES ('CleanupJob', '${job.cron}');
INSERT INTO job_rows (JobName, CronExpression) VALUES ('${job.name}', '0 0 5 * * *');
INSERT INTO job_rows (JobName, CronExpression, Method) VALUES ('ReportJob', '0 0 2 * * *', 'run');
INSERT INTO job_rows (JobName, CronExpression) VALUES ('PollJob', '0 0 10 * * *');
INSERT INTO job_rows (JobName, CronExpression) VALUES ('CleanupJob', 'not a real cron schedule value');
INSERT INTO job_rows (JobName, CronExpression) VALUES ('UnknownJobName', '0 0 13 * * *');
INSERT INTO job_rows (JobName, CronExpression) VALUES ('NoHandlerJob', '0 0 12 * * *');
INSERT INTO job_rows (JobName, CronExpression) VALUES ('NoSuchClass', '0 0 14 * * *');
-- INSERT INTO job_rows (JobName, CronExpression) VALUES ('CleanupJob', '0 0 7 * * *');
INSERT INTO job_rows (JobName, CronExpression) VALUES ('CleanupJob', 'every day at 5 please now');
INSERT INTO job_rows (JobName, CronExpression) VALUES ('CleanupJob', '0 0 74 * * *');
INSERT INTO job_rows (JobName, CronExpression) VALUES ('CleanupJob', '30 59 23 31 12 7 2025');
CREATE TABLE Night_Work (JobName VARCHAR(64), JobClass VARCHAR(128), CronExpr VARCHAR(64), HandlerMethod VARCHAR(64));
INSERT INTO Night_Work (JobName, JobClass, CronExpr, HandlerMethod) VALUES ('nightly', 'com.example.jobs.ReportJob', '0 7 7 * * *', 'run');
