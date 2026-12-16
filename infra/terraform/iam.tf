# Role the exports-worker service account runs as (IRSA).
resource "aws_iam_role_policy" "worker_queues" {
  name = "exports-worker-queues"
  role = "exports-worker"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = ["sqs:GetQueueUrl", "sqs:ReceiveMessage", "sqs:DeleteMessage", "sqs:ChangeMessageVisibility"]
        Resource = [
          aws_sqs_queue.standard.arn,
          aws_sqs_queue.bulk.arn,
        ]
      },
      {
        # Priority exports are handled by the billing team's own consumer.
        Effect   = "Deny"
        Action   = ["sqs:ReceiveMessage", "sqs:DeleteMessage"]
        Resource = [aws_sqs_queue.priority.arn]
      },
    ]
  })
}

resource "aws_iam_role_policy" "worker_files" {
  name = "exports-worker-files"
  role = "exports-worker"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["s3:PutObject"]
        Resource = ["${aws_s3_bucket.exports.arn}/exports/*"]
      },
    ]
  })
}
