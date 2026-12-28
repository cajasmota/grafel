variable "name" {}
variable "env" {}
locals { full = "${var.env}-${var.name}" }
resource "aws_sqs_queue" "dlq" { name = "${local.full}-dlq" }
resource "aws_sqs_queue" "main" {
  name = local.full
  redrive_policy = jsonencode({ deadLetterTargetArn = aws_sqs_queue.dlq.arn })
}
output "queue_url" { value = aws_sqs_queue.main.url }
output "queue_arn" { value = aws_sqs_queue.main.arn }
