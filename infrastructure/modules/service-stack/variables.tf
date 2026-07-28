variable "project_name" {
  description = "Short project identifier used in resource names."
  type        = string
  default     = "event-sync"
}

variable "service_name" {
  description = "Service identifier applied to AWS resources as the Service tag."
  type        = string
  default     = "event-sync-service"
}

variable "environment" {
  description = "Deployment environment name."
  type        = string
}

variable "aws_region" {
  description = "AWS region."
  type        = string
}

variable "backend_image" {
  description = "Fully qualified backend container image."
  type        = string
}

variable "frontend_image" {
  description = "Fully qualified frontend container image."
  type        = string
}

variable "vpc_cidr" {
  description = "CIDR for the environment VPC."
  type        = string
}

variable "availability_zone_count" {
  description = "Number of availability zones. Two is the minimum for an ALB."
  type        = number
  default     = 2

  validation {
    condition     = var.availability_zone_count >= 2
    error_message = "At least two availability zones are required."
  }
}

variable "single_nat_gateway" {
  description = "Use one shared NAT gateway to reduce non-production cost. Disable for AZ-resilient production egress."
  type        = bool
  default     = true
}

variable "enable_container_insights" {
  description = "Enable ECS Container Insights metrics. Disable for low-cost demo environments."
  type        = bool
  default     = true
}

variable "frontend_cpu" {
  type    = number
  default = 256
}

variable "frontend_memory" {
  type    = number
  default = 512
}

variable "backend_cpu" {
  type    = number
  default = 256
}

variable "backend_memory" {
  type    = number
  default = 512
}

variable "frontend_desired_count" {
  type    = number
  default = 1
}

variable "backend_desired_count" {
  description = "Must remain 1 while SQLite is in use."
  type        = number
  default     = 1

  validation {
    condition     = var.backend_desired_count == 1
    error_message = "SQLite on EFS supports only one backend writer; migrate to a managed database before scaling out."
  }
}

variable "certificate_arn" {
  description = "Optional ACM certificate ARN. When set, HTTPS is enabled and HTTP redirects."
  type        = string
  default     = null
}

variable "log_retention_days" {
  type    = number
  default = 30
}

variable "tags" {
  type    = map(string)
  default = {}
}
