variable "aws_region" {
    description = "AWS resource deployment region"
    type = string
    default = "us-east-1"
}

variable "project_name" {
    description = "A unique name for the project to prefix resources"
    type = string
    default = "ai-image-analyzer"
}

variable "environment" {
    description = "Deployment environment(e.g.:- dev, staging)"
    type = string
    default = "dev"
}