output "application_url" {
  value = "${var.certificate_arn == null ? "http" : "https"}://${aws_lb.this.dns_name}"
}

output "alb_dns_name" {
  value = aws_lb.this.dns_name
}

output "ecs_cluster_name" {
  value = aws_ecs_cluster.this.name
}

output "frontend_service_name" {
  value = aws_ecs_service.frontend.name
}

output "backend_service_name" {
  value = aws_ecs_service.backend.name
}

output "ecs_execution_role_arn" {
  description = "IAM role used by ECS to pull ECR images and publish container logs."
  value       = aws_iam_role.execution.arn
}

output "ecs_task_role_arn" {
  description = "IAM role assumed by the application containers at runtime."
  value       = aws_iam_role.task.arn
}
