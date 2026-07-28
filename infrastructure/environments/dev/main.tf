resource "aws_ecr_repository" "backend" {
  name                 = "${var.project_name}-${var.environment}-backend"
  image_tag_mutability = "IMMUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }
}

resource "aws_ecr_repository" "frontend" {
  name                 = "${var.project_name}-${var.environment}-frontend"
  image_tag_mutability = "IMMUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }
}

resource "aws_ecr_lifecycle_policy" "backend" {
  repository = aws_ecr_repository.backend.name
  policy = jsonencode({
    rules = [{
      rulePriority = 1
      description  = "Keep the 30 most recent images"
      selection = {
        tagStatus   = "any"
        countType   = "imageCountMoreThan"
        countNumber = 30
      }
      action = { type = "expire" }
    }]
  })
}

resource "aws_ecr_lifecycle_policy" "frontend" {
  repository = aws_ecr_repository.frontend.name
  policy     = aws_ecr_lifecycle_policy.backend.policy
}

module "service_stack" {
  source = "../../modules/service-stack"

  project_name              = var.project_name
  service_name              = var.service_name
  environment               = var.environment
  aws_region                = var.aws_region
  vpc_cidr                  = "10.10.0.0/16"
  backend_image             = "${aws_ecr_repository.backend.repository_url}:${var.image_tag}"
  frontend_image            = "${aws_ecr_repository.frontend.repository_url}:${var.image_tag}"
  certificate_arn           = var.certificate_arn
  enable_container_insights = false
  log_retention_days        = 14
}
