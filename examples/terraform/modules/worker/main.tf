variable "env" {}
variable "queue_url" {}
variable "queue_arn" {}
resource "aws_ecs_task_definition" "worker" {
  family = "${var.env}-worker"
  container_definitions = jsonencode([{
    name = "worker"
    environment = [{ name = "DB_PASSWORD", value = "never-in-the-graph" }, { name = "LOG_LEVEL", value = "info" }, { name = "SQS_QUEUE_URL", value = var.queue_url }]
  }])
}
resource "aws_lambda_function" "notify" {
  function_name = "${var.env}-notify"
  environment {
    variables = {
      QUEUE_URL = var.queue_url
    }
  }
}
resource "aws_lambda_event_source_mapping" "m" {
  event_source_arn = var.queue_arn
  function_name = aws_lambda_function.notify.arn
}
