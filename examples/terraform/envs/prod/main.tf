locals {
  env = "prod"
  queue = "dispatch${var.suffix != "" ? "-${var.suffix}" : ""}"
}
variable "suffix" { default = "" }
module "queue" {
  source = "../../modules/sqs-queue"
  name = local.queue
  env = local.env
}
module "worker" {
  source = "../../modules/worker"
  env = local.env
  queue_url = module.queue.queue_url
  queue_arn = module.queue.queue_arn
}
