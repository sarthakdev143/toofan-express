# RDS PostgreSQL for primary database
resource "aws_db_instance" "toofan_postgres" {
  identifier           = "toofan-postgres"
  engine               = "postgres"
  engine_version       = "16.3"
  instance_class       = "db.r6g.large"
  allocated_storage    = 200
  storage_encrypted    = true

  db_name  = "toofan"
  username = "toofan"
  password = var.db_password

  vpc_security_group_ids = [aws_security_group.rds.id]
  db_subnet_group_name   = aws_db_subnet_group.toofan.name

  backup_retention_period = 7
  backup_window          = "03:00-04:00"
  maintenance_window     = "sun:04:00-sun:05:00"

  multi_az               = true
  deletion_protection    = true
  skip_final_snapshot    = false
  final_snapshot_identifier = "toofan-postgres-final"

  tags = {
    Environment = var.environment
    Application = "toofan-express"
  }
}

resource "aws_db_subnet_group" "toofan" {
  name       = "toofan-db-subnet-group"
  subnet_ids = aws_subnet.private[*].id
}

variable "db_password" {
  type      = string
  sensitive = true
}
