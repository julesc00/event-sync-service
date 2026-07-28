output "application_url" {
  value = module.service_stack.application_url
}

output "backend_repository_url" {
  value = aws_ecr_repository.backend.repository_url
}

output "frontend_repository_url" {
  value = aws_ecr_repository.frontend.repository_url
}

output "ecs_cluster_name" {
  value = module.service_stack.ecs_cluster_name
}

output "ecs_execution_role_arn" {
  value = module.service_stack.ecs_execution_role_arn
}

output "ecs_task_role_arn" {
  value = module.service_stack.ecs_task_role_arn
}
