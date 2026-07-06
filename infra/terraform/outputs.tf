output "eks_cluster_endpoint" {
  value = aws_eks_cluster.toofan.endpoint
}

output "eks_cluster_name" {
  value = aws_eks_cluster.toofan.name
}

output "rds_endpoint" {
  value = aws_db_instance.toofan_postgres.endpoint
  sensitive = true
}

output "rds_arn" {
  value = aws_db_instance.toofan_postgres.arn
}
