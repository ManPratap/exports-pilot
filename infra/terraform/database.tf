resource "aws_db_parameter_group" "exports" {
  name   = "exports-pg16"
  family = "postgres16"

  parameter {
    name         = "max_connections"
    value        = "100"
    apply_method = "pending-reboot"
  }
}

resource "aws_db_instance" "exports" {
  identifier           = "exports"
  engine               = "postgres"
  engine_version       = "16.4"
  instance_class       = "db.t4g.small"
  allocated_storage    = 20
  storage_encrypted    = true
  parameter_group_name = aws_db_parameter_group.exports.name
  db_subnet_group_name = "exports-db"

  username                    = "exports"
  manage_master_user_password = true
  backup_retention_period     = 7
  deletion_protection         = true
  final_snapshot_identifier   = "exports-final"
}
