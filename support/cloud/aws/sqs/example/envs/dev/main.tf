module "orders" {
  source = "../../modules/orders"
  name   = "dev-orders"
}
module "left" {
  source = "../../modules/left"
}
module "right" {
  source = "../../modules/right"
}
resource "aws_sqs_queue" "shard" {
  for_each = toset(["a", "b", "c"])
  name     = "shard-${each.key}"
}
resource "aws_sqs_queue" "never" {
  count = 0
  name  = "never"
}
