variable "region" {
  type    = string
  default = "eu-central-1"
}

variable "project" {
  type    = string
  default = "bildverarbeitung"
}

variable "alarm_email" {
  type = string
}

variable "budget_limit" {
  type    = number
  default = 10
}
