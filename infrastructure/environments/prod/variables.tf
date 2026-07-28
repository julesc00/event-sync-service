variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "project_name" {
  type    = string
  default = "event-sync"
}

variable "service_name" {
  type    = string
  default = "event-sync-service"
}

variable "environment" {
  type    = string
  default = "prod"

  validation {
    condition     = var.environment == "prod"
    error_message = "This root module provisions only the prod environment."
  }
}

variable "image_tag" {
  description = "Immutable image tag, normally the Git commit SHA."
  type        = string
  default     = "latest"
}

variable "certificate_arn" {
  type    = string
  default = null
}
