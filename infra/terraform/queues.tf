resource "aws_sqs_queue" "dead_letter" {
  name                      = "exports-dead-letter"
  message_retention_seconds = 1209600
}

resource "aws_sqs_queue" "standard" {
  name                       = "exports-standard"
  visibility_timeout_seconds = 60
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.dead_letter.arn
    maxReceiveCount     = 5
  })
}

resource "aws_sqs_queue" "bulk" {
  name                       = "exports-bulk"
  visibility_timeout_seconds = 60
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.dead_letter.arn
    maxReceiveCount     = 5
  })
}

resource "aws_sqs_queue" "priority" {
  name                       = "exports-priority"
  visibility_timeout_seconds = 60
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.dead_letter.arn
    maxReceiveCount     = 5
  })
}
